import pandas as pd, numpy as np

tx = pd.read_csv("data/clean/transactions_clean.csv", parse_dates=["InvoiceDate"])
rfm = pd.read_csv("data/clean/rfm_customers.csv")
df = tx.merge(rfm[["CustomerID", "segment"]], on="CustomerID")

# ---------- 1. how concentrated is revenue? ----------
cust = rfm.sort_values("monetary", ascending=False).reset_index(drop=True)
total = cust["monetary"].sum()
n20 = int(len(cust) * 0.2)
print("=== REVENUE CONCENTRATION ===")
print(f"Top 10 customers bring in {cust['monetary'].head(10).sum() / total * 100:.1f} percent of revenue")
print(f"Top 20 percent of customers ({n20:,}) bring in {cust['monetary'].head(n20).sum() / total * 100:.1f} percent of revenue")
print(f"Biggest single customer: ID {int(cust.loc[0, 'CustomerID'])}, {cust.loc[0, 'monetary']:,.0f} pounds ({cust.loc[0, 'monetary'] / total * 100:.1f} percent)")

# ---------- 2. typical customer per segment (medians, not averages) ----------
med = rfm.groupby("segment").agg(
    customers=("CustomerID", "count"),
    median_days_since_order=("recency", "median"),
    median_orders=("frequency", "median"),
    median_spend=("monetary", "median"),
).round(1)

# ---------- 3. order size per segment ----------
orders = df.groupby(["segment", "InvoiceNo"]).agg(
    order_value=("Revenue", "sum"), items=("Quantity", "sum")).reset_index()
basket = orders.groupby("segment").agg(
    avg_order_value=("order_value", "mean"),
    avg_items_per_order=("items", "mean"),
).round(1)

# ---------- 4. where do they live? ----------
df["uk_revenue"] = np.where(df["Country"] == "United Kingdom", df["Revenue"], 0)
geo = df.groupby("segment").agg(uk_rev=("uk_revenue", "sum"), rev=("Revenue", "sum"))
geo["uk_share_pct"] = (geo["uk_rev"] / geo["rev"] * 100).round(0)

profile = med.join(basket).join(geo[["uk_share_pct"]])
print("\n=== SEGMENT PROFILE (typical customer) ===")
print(profile.to_string())

# ---------- 5. what do they buy? ----------
prod = df.groupby(["segment", "Description"])["Revenue"].sum().reset_index()
top3 = (prod.sort_values(["segment", "Revenue"], ascending=[True, False])
            .groupby("segment").head(3))
print("\n=== TOP 3 PRODUCTS BY REVENUE IN EACH SEGMENT ===")
for seg, grp in top3.groupby("segment"):
    print(f"\n{seg}")
    for _, row in grp.iterrows():
        print(f"   {row['Description']}  ({row['Revenue']:,.0f})")

profile.to_csv("data/clean/segment_profile.csv")
print("\nSaved: data/clean/segment_profile.csv")
