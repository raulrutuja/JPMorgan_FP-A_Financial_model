# JPMorgan Chase & Co., Financial Model & Variance Analysis

An end-to-end, 5-tab driver-based financial model for JPMorgan Chase (FY22–FY25), 
built to practice FP&A-style forecasting, variance analysis, and financial modeling 
using real public company data.

## What it does
- **Automated data extraction**: Pulls JPMorgan Chase's historical financials directly 
  from SEC EDGAR's XBRL API using Python, feeding a raw data layer in the model.
- **Assumptions tab**: Classifies revenue, expense, and provision drivers by sensitivity 
  type (rate, volume, credit-cycle) with rationale-backed FY25 forecast inputs.
- **Income Statement & Balance Sheet tabs**: Fully formula-driven, including key capital 
  ratios (ROE, Efficiency Ratio, NIM, CET1).
- **Variance analysis**: Compares FY25 forecast vs. actual results, with written 
  root-cause commentary and next-action ownership.
- **Executive summary**: Key findings condensed into a 2-slide presentation.

## Files
- `JPMorgan_Chase_Financial_Model_FY22-25.xlsx` — the full 5-tab model
- `JPMorgan_Chase_Variance_Analysis_Summary.pptx` — 2-slide executive summary
- `jpm_forecast_model/pull_data.py` — SEC EDGAR data extraction script

## Tools used
Excel, Python (SEC EDGAR XBRL API), PowerPoint 
