import requests
import pandas as pd

# ============================================================
# JPMORGAN CHASE & CO. — FY2025 ACTUAL DATA
# SEC EDGAR COMPANY FACTS
# ============================================================

CIK = "0000019617"
URL = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{CIK}.json"

headers = {
    "User-Agent": "Rutuja Raul raulrutuja724@gmail.com",
    "Accept-Encoding": "gzip, deflate",
    "Host": "data.sec.gov"
}

# ------------------------------------------------------------
# 1. Pull SEC Company Facts
# ------------------------------------------------------------

response = requests.get(URL, headers=headers)

print("HTTP Status:", response.status_code)

if response.status_code != 200:
    print("SEC request failed.")
    print(response.text)
    raise SystemExit

data = response.json()

print("Company:", data["entityName"])
print("CIK:", data["cik"])


# ------------------------------------------------------------
# 2. SEC concepts already validated for JPM
# ------------------------------------------------------------

concepts = {
    "Total Net Revenue": "Revenues",
    "Net Interest Income": "InterestIncomeExpenseNet",
    "Non-Interest Revenue": "NoninterestIncome",
    "Non-Interest Expense": "NoninterestExpense",
    "Provision for Credit Losses": "ProvisionForLoanLeaseAndOtherLosses",
    "Pre-Tax Income":
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
    "Income Tax Expense": "IncomeTaxExpenseBenefit",
    "Net Income": "NetIncomeLoss",
    "Diluted EPS": "EarningsPerShareDiluted",
    "Avg. Diluted Shares":
        "WeightedAverageNumberOfDilutedSharesOutstanding",
    "Total Assets": "Assets",
    "Total Stockholders' Equity": "StockholdersEquity"
}


# ------------------------------------------------------------
# 3. Extract FY2025 annual 10-K value
# ------------------------------------------------------------

def get_fy25_value(tag):

    us_gaap = data.get("facts", {}).get("us-gaap", {})

    # Check whether the tag exists
    if tag not in us_gaap:
        return None, "TAG DOES NOT EXIST"

    units = us_gaap[tag].get("units", {})

    if not units:
        return None, "TAG EXISTS BUT HAS NO UNITS"

    # Find USD / shares / USD per share as appropriate
    records = None
    selected_unit = None

    preferred_units = [
        "USD",
        "USD/shares",
        "shares"
    ]

    for unit in preferred_units:
        if unit in units:
            records = units[unit]
            selected_unit = unit
            break

    if records is None:
        selected_unit = list(units.keys())[0]
        records = units[selected_unit]

    df = pd.DataFrame(records)

    if df.empty:
        return None, "TAG EXISTS BUT HAS NO RECORDS"

    # --------------------------------------------------------
    # Only FY2025 annual 10-K records
    # --------------------------------------------------------

    annual = df[
        (df["form"] == "10-K") &
        (df["fp"] == "FY") &
        (df["fy"] == 2025)
    ].copy()

    if annual.empty:
        return None, "TAG EXISTS BUT HAS NO USABLE FY2025 10-K VALUE"

    # --------------------------------------------------------
    # For income-statement items, require FY2025 period
    # ending 2025-12-31.
    #
    # For balance-sheet items, only the end date matters.
    # --------------------------------------------------------

    if "start" in annual.columns:

        duration_records = annual[
            annual["start"].astype(str).str.startswith("2025") &
            annual["end"].astype(str).str.startswith("2025")
        ].copy()

        if not duration_records.empty:
            annual = duration_records

    else:

        annual = annual[
            annual["end"].astype(str).str.startswith("2025")
        ].copy()

    if annual.empty:
        return None, "NO USABLE FY2025 YEAR-END RECORD"

    # --------------------------------------------------------
    # Deduplicate:
    # If multiple filings contain FY2025, use the latest
    # filed 10-K record.
    # --------------------------------------------------------

    annual = annual.sort_values("filed")

    latest = annual.iloc[-1]

    return latest["val"], None


# ------------------------------------------------------------
# 4. Pull FY2025 actuals
# ------------------------------------------------------------

results = {}
warnings = []

print("\n")
print("=" * 90)
print("FY2025 ACTUAL EXTRACTION")
print("=" * 90)

for line_item, tag in concepts.items():

    value, warning = get_fy25_value(tag)

    results[line_item] = value

    if warning:
        warnings.append(
            f"{line_item}: {warning} [{tag}]"
        )
    else:
        print(f"{line_item}: {value}")


# ------------------------------------------------------------
# 5. Create output table
# ------------------------------------------------------------

output = pd.DataFrame(
    {"FY25A": results}
)

print("\n")
print("=" * 90)
print("JPMORGAN CHASE & CO. — FY2025 ACTUALS")
print("=" * 90)

print(output.to_string())


# ------------------------------------------------------------
# 6. Warnings
# ------------------------------------------------------------

print("\n")
print("=" * 90)
print("WARNINGS / MISSING DATA")
print("=" * 90)

if warnings:

    for warning in warnings:
        print("-", warning)

else:

    print("No missing or unusable FY2025 requested line items.")


# ------------------------------------------------------------
# 7. Save CSV
# ------------------------------------------------------------

output.to_csv(
    "jpm_fy25_actuals.csv",
    index=True
)

print("\n")
print("=" * 90)
print("CSV OUTPUT")
print("=" * 90)

print("Saved: jpm_fy25_actuals.csv")
print("Location: Same folder as pull_fy25_actual.py")