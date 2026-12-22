# Retail Sales Analytics | Python, pandas & SQL

A reproducible learning project that asks: which categories and months contribute most to net sales, and where are returns concentrated?

![Dashboard](dashboard.png)

## Workflow
1. Generate a deterministic simulated retail dataset (1,500 orders and deliberately duplicated rows).
2. Validate dates, prices, quantities and discounts. Deduplicate by order ID.
3. Compute net sales after discounts; returned and cancelled orders count as no completed sales.
4. Query monthly revenue, product category and regional performance using SQLite SQL.
5. Export tables and build a visual dashboard. Reconcile SQL totals with pandas using automated tests.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python analysis.py
python -m unittest -v
```

For Windows use `.venv\Scripts\activate`. See [findings](findings.md) and the sample output CSVs in this repository. Running the script recreates the full outputs folder.

## Limitations and next milestone
The transactions are synthetic. No real-world revenue claims or margin estimates are possible. Cleaned orders are stored in memory rather than a production database.

**Practice task:** Write a new SQL query reporting completed order counts and average net sales by region, then explain why returned orders are excluded. Add a test to verify your result.

**Attribution:** AI-assisted learning starter prepared for Prajyot Hattarge. Review and run the code, implement the practice task independently, and document your own changes before presenting it as your project experience.
