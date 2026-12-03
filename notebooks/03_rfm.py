import pandas as pd, numpy as np, sqlite3

df = pd.read_csv("data/clean/transactions_clean.csv", parse_dates=["InvoiceDate"])
snapshot = df["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)
print("Reference date (treated as today):", snapshot.date())

# ---------- one row per customer ----------
rfm = df.groupby("CustomerID").agg(
    last_purchase=("InvoiceDate", "max"),
    frequency=("InvoiceNo", "nunique"),
    monetary=("Revenue", "sum"),
).reset_index()
rfm["recency"] = (snapshot - rfm["last_purchase"].dt.normalize()).dt.days

print("\nCustomers:", len(rfm))
print("\nR, F, M summary:")
print(rfm[["recency", "frequency", "monetary"]].describe().round(1))

# ---------- scores from 1 to 5 (5 is best) ----------
rfm["R"] = pd.qcut(rfm["recency"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["F"] = pd.cut(rfm["frequency"], bins=[0, 1, 2, 4, 8, np.inf], labels=[1, 2, 3, 4, 5]).astype(int)
rfm["M"] = pd.qcut(rfm["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)

print("\nCustomers per frequency score:")
print(rfm["F"].value_counts().sort_index())

# ---------- segments ----------
r, f = rfm["R"], rfm["F"]
conditions = [
    (r >= 4) & (f >= 4),
    (r >= 3) & (f >= 3),
    (r >= 4) & (f <= 2),
    (r == 3) & (f <= 2),
    (r <= 2) & (f >= 3),
    (r <= 2) & (f <= 2),
]
names = ["Champions", "Loyal Customers", "New Customers",
         "Potential Loyalists", "At Risk", "Lost or Hibernating"]
rfm["segment"] = np.select(conditions, names, default="Other")

# ---------- segment table ----------
seg = rfm.groupby("segment").agg(
    customers=("CustomerID", "count"),
    avg_days_since_order=("recency", "mean"),
    avg_orders=("frequency", "mean"),
    avg_spend=("monetary", "mean"),
    revenue=("monetary", "sum"),
).reset_index()
seg["pct_customers"] = seg["customers"] / seg["customers"].sum() * 100
seg["pct_revenue"] = seg["revenue"] / seg["revenue"].sum() * 100
seg = seg.sort_values("revenue", ascending=False).round(1)

print("\n=== SEGMENTS ===")
print(seg.to_string(index=False))

# ---------- save ----------
rfm_out = rfm.drop(columns=["last_purchase"])
rfm_out.to_csv("data/clean/rfm_customers.csv", index=False)
seg.to_csv("data/clean/rfm_segments.csv", index=False)
with sqlite3.connect("data/clean/retail.db") as con:
    rfm_out.to_sql("rfm", con, if_exists="replace", index=False)
print("\nSaved: data/clean/rfm_customers.csv, data/clean/rfm_segments.csv, table rfm in retail.db")
