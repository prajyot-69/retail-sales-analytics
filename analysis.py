"""Reproducible retail analytics practice using simulated transactions."""
from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"

def generate_orders(seed=42, n=1500):
    rng = np.random.default_rng(seed)
    category = rng.choice(["Electronics", "Clothing", "Grocery", "Home"], n, p=[.22,.28,.32,.18])
    prices = {"Electronics": 2400, "Clothing": 850, "Grocery": 180, "Home": 1150}
    orders = pd.DataFrame({
        "order_id": range(1,n+1),
        "order_date": pd.Timestamp("2025-01-01")+pd.to_timedelta(rng.integers(0,365,n),unit="D"),
        "region": rng.choice(["West","North","South","East"],n),
        "category": category,
        "quantity": rng.integers(1,6,n),
        "unit_price_inr": np.round([prices[c]*rng.uniform(.8,1.2) for c in category],2),
        "discount_pct": rng.choice([0,.05,.10,.15],n),
        "status": rng.choice(["completed","returned","cancelled"],n,p=[.91,.05,.04]),
    })
    return pd.concat([orders,orders.iloc[:12]],ignore_index=True)

def clean_orders(raw):
    df = raw.drop_duplicates("order_id").copy()
    df["order_date"] = pd.to_datetime(df["order_date"],errors="coerce")
    df = df.dropna(subset=["order_date","unit_price_inr","quantity"])
    df = df[(df.quantity>0)&(df.unit_price_inr>=0)&(df.discount_pct.between(0,1))]
    df["net_sales_inr"] = np.where(df.status.eq("completed"),
        (df.quantity*df.unit_price_inr*(1-df.discount_pct)).round(2),0)
    return df

def summarize(df):
    with sqlite3.connect(":memory:") as conn:
        df.to_sql("orders",conn,index=False)
        monthly=pd.read_sql_query("""
            SELECT strftime('%Y-%m',order_date) AS month,
                   ROUND(SUM(net_sales_inr),2) AS revenue,
                   SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END) AS completed_orders
            FROM orders GROUP BY month ORDER BY month
            """,conn)
        by_category=pd.read_sql_query("""
            SELECT category, ROUND(SUM(net_sales_inr),2) AS revenue,
                   COUNT(*) AS total_orders,
                   ROUND(100.0*SUM(CASE WHEN status='returned' THEN 1 ELSE 0 END)/COUNT(*),2) AS return_rate_pct
            FROM orders GROUP BY category ORDER BY revenue DESC
            """,conn)
        regions=pd.read_sql_query("""
            SELECT region, ROUND(SUM(net_sales_inr),2) AS revenue
            FROM orders GROUP BY region ORDER BY revenue DESC
            """,conn)
    return monthly,by_category,regions

def main():
    OUT.mkdir(exist_ok=True)
    raw=generate_orders()
    df=clean_orders(raw)
    monthly,categories,regions=summarize(df)
    for name,table in [("monthly",monthly),("categories",categories),("regions",regions)]:
        table.to_csv(OUT/f"{name}.csv",index=False)
    raw.to_csv(OUT/"sample_orders.csv",index=False)
    revenue=df.net_sales_inr.sum()
    completed=df.status.eq("completed").sum()
    fig,axs=plt.subplots(1,2,figsize=(12,5),layout="constrained")
    fig.suptitle("Retail performance | simulated orders",fontsize=16,fontweight="bold")
    axs[0].plot(monthly.month,monthly.revenue/1000,marker="o",color="#176b87")
    axs[0].set(title="Monthly net sales",ylabel="Revenue (₹ thousands)")
    axs[0].tick_params(axis="x",rotation=60)
    axs[1].barh(categories.category,categories.revenue/1000,color="#228b89")
    axs[1].invert_yaxis()
    axs[1].set(title="Net sales by category",xlabel="Revenue (₹ thousands)")
    fig.savefig(OUT/"dashboard.png",dpi=150)
    plt.close(fig)
    findings=f"""## Reproduced findings
- {len(raw)-len(df)} duplicate records removed; {len(df)} valid, unique orders.
- Completed orders: {completed}; total net sales: INR {revenue:,.2f}; average completed order value: INR {revenue/completed:,.2f}.
- Leading category: {categories.iloc[0].category} (INR {categories.iloc[0].revenue:,.2f}).
- Highest monthly net sales: {monthly.loc[monthly.revenue.idxmax(),'month']}.
- Highest category return rate: {categories.loc[categories.return_rate_pct.idxmax(),'category']}.
These are simulated data outcomes, not real commercial findings.
"""
    (OUT/"findings.md").write_text(findings)
    print(findings)
if __name__=="__main__":
    main()
