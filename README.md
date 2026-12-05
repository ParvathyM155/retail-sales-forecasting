# Retail Analytics & AI-Powered Sales Forecasting System

Capstone project — analytics, forecasting and segmentation for a national retail chain, built on
two years of transaction data across 8 stores.

## What's in here

```
Major_Project/
├── data/
│   ├── 4877028-Retail_Sales_Data.xlsx      # original raw file, untouched
│   ├── cleaned_retail_sales.csv            # after date-parsing + feature engineering (from the notebook)
│   ├── monthly_revenue.csv                 # aggregated monthly revenue series
│   ├── category_revenue.csv / region_revenue.csv
│   ├── store_performance_summary.csv
│   ├── store_segments.csv                  # KMeans output, feeds the dashboard's Segments tab
│   └── forecast_table.csv / revenue_forecast_next6months.csv
│
├── notebook/
│   ├── Retail_Sales_Forecasting_Analysis.ipynb   # the actual analysis — start here
│   └── charts/                             # PNGs saved out of the notebook
│
├── dashboard/
│   └── app.py                              # Streamlit dashboard, reads from ../data
│
├── requirements.txt
└── README.md   (you are here)
```

## Running it

1. **Clone the repo and set up the environment** (Python 3.10+ recommended):
   ```bash
   git clone https://github.com/ParvathyM155/retail-sales-forecasting.git
   cd retail-sales-forecasting
   pip install -r requirements.txt
   ```

2. **(Optional) Re-run the analysis notebook** — it does the cleaning, EDA, forecasting and
   segmentation, and writes out the summary CSVs the dashboard depends on. These files are already
   included, so you can skip straight to step 3 if you just want to see the dashboard.
   ```bash
   jupyter notebook notebook/Retail_Sales_Forecasting_Analysis.ipynb
   ```
   (Or open it in VS Code / JupyterLab and "Run All".)

3. **Launch the dashboard:**
   ```bash
   cd dashboard
   streamlit run app.py
   ```
   It opens at `http://localhost:8501`. Use the sidebar filters (region, category, date range) —
   the KPI row at the top always reflects the whole dataset, everything else respects the filters.

## Things worth knowing

- The `Date` column in the raw file comes in **two different formats** mixed together — the
  notebook handles this in section 3, but if you swap in a different data extract, double-check
  that the parsing step still holds.
- The 6-month forecast is built on only 24 months of history, which is thin for capturing
  seasonality properly. It's flagged as directional in the notebook — treat it as an indicative
  trend, not a precise prediction.
- Store segmentation is done on 8 stores, so treat the exact cluster boundaries as illustrative
  rather than statistically bulletproof. The *behavioural groupings* (promo-heavy vs. steady vs.
  premium) are the useful takeaway, not the precise cutoffs.

## Re-running after new data lands

If you get an updated extract, drop it into `data/` (matching the original column names) and update
the `pd.read_excel(...)` path at the top of the notebook, then re-run top to bottom. Everything
downstream (dashboard, summary CSVs) is derived from what the notebook writes out, so a clean re-run keeps everything in sync.

## Author

Parvathy M — [GitHub](https://github.com/ParvathyM155)