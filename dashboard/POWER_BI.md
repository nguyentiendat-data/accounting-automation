# Power BI Desktop — manual build guide (PBIX not supplied)
The working dashboard is `index.html` (offline HTML). A genuine `.pbix` requires Power BI Desktop on Windows, which is not available in this execution environment. Do not rename an HTML file to `.pbix`.

1. Run `python -m src.etl --reset` from project root.
2. In Power BI Desktop: Get Data > Text/CSV > import `data/processed/monthly_finance.csv`, `bank_reconciliation.csv`, `document_reconciliation.csv`, `unallocated_bank.csv`. Keep table names as written. Load data with correct types: integer VND, date for transaction_date / due_date, text for month and status.
3. These are separate fact/report tables at different grains. Do not join by month or duplicate IDs. For the initial report, use month slicer only for monthly_finance visuals and leave reconciliation totals unfiltered. A shared date dimension can be implemented later with relationships by actual dates.
4. New measure: paste each line from `measures.dax` separately. Format VND as whole number and Bank Match Rate as percentage.
5. Create cards for Revenue, Expenses, Operating Result, Net Cash and Bank Match Rate. Clustered column chart by month, revenue and expenses. Line chart net cash by month. Bar charts by bank/document status. Add tables for exceptions and unallocated payments. Disable month slicer interactions with full-period reconciliation visual cards.
6. Verify against `data/processed/summary.json` for the full period; save as `financial_dashboard.pbix`. Refresh CSV after pipeline runs. Actual Power BI import, DAX and layout are not validated here.
