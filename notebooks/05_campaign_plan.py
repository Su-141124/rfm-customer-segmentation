import pandas as pd

tx = pd.read_csv("data/clean/transactions_clean.csv", parse_dates=["InvoiceDate"], dtype={"InvoiceNo": str})
rfm = pd.read_csv("data/clean/rfm_customers.csv")
df = tx.merge(rfm[["CustomerID", "segment"]], on="CustomerID")

orders = df.groupby(["segment", "InvoiceNo"])["Revenue"].sum().reset_index()
aov = orders.groupby("segment")["Revenue"].mean()
med_spend = rfm.groupby("segment")["monetary"].median()
n = rfm.groupby("segment")["CustomerID"].count()
total_revenue = rfm["monetary"].sum()

plan = {
    "Champions": dict(
        action="Thank them and give early access to new ranges. No discounts, because they already buy without them.",
        channel="Personal email from an account manager",
        goal="Keep them active",
        kpi="Share of Champions who order again within 60 days",
        success="a Champion who would otherwise have gone quiet stays active",
        rates=(0.02, 0.05, 0.08),
        value=med_spend["Champions"]),
    "Loyal Customers": dict(
        action="Offer a volume bundle or a tiered reward that makes a bigger basket worthwhile.",
        channel="Email",
        goal="Move them towards Champion level spend",
        kpi="Share who raise their spend to Champion level within 6 months",
        success="a Loyal customer starts spending at the Champion median",
        rates=(0.05, 0.10, 0.15),
        value=med_spend["Champions"] - med_spend["Loyal Customers"]),
    "At Risk": dict(
        action="Win-back email that refers to what they bought before, with a time limited offer on those products.",
        channel="Email, then a phone call for the biggest accounts",
        goal="Get a repeat order within 30 days",
        kpi="Reactivation rate within 60 days of the campaign",
        success="an At Risk customer places one more order",
        rates=(0.05, 0.10, 0.15),
        value=aov["At Risk"]),
    "New Customers": dict(
        action="Welcome series, then a second order offer within three weeks of the first purchase.",
        channel="Email",
        goal="Get a second order",
        kpi="Second order rate within 45 days",
        success="a new customer places a second order",
        rates=(0.15, 0.25, 0.35),
        value=aov["New Customers"]),
    "Potential Loyalists": dict(
        action="Recommend related products and show bestsellers from the categories they already buy.",
        channel="Email and on-site recommendations",
        goal="Build the habit of ordering",
        kpi="Orders per customer over the next 90 days",
        success="a customer places one more order",
        rates=(0.10, 0.15, 0.20),
        value=aov["Potential Loyalists"]),
    "Lost or Hibernating": dict(
        action="One low cost last attempt, then stop messaging them and save the budget.",
        channel="A single email",
        goal="Recover a few cheaply and avoid wasted spend",
        kpi="Reactivation rate and cost per reactivated customer",
        success="a lost customer places one more order",
        rates=(0.01, 0.02, 0.03),
        value=aov["Lost or Hibernating"]),
}

rows = []
for seg, p in plan.items():
    lo, base, hi = p["rates"]
    c = int(n[seg])
    rows.append(dict(
        segment=seg, customers=c, action=p["action"], channel=p["channel"],
        goal=p["goal"], kpi=p["kpi"], what_counts_as_success=p["success"],
        rate_low=lo, rate_base=base, rate_high=hi,
        value_per_success=round(p["value"], 0),
        value_low=round(c * lo * p["value"], 0),
        value_base=round(c * base * p["value"], 0),
        value_high=round(c * hi * p["value"], 0)))

out = pd.DataFrame(rows)
out.to_csv("data/clean/campaign_plan.csv", index=False)

print("=== CAMPAIGN PLAN ===")
for r in rows:
    print(f"\n{r['segment']}  ({r['customers']:,} customers)")
    print(f"  Action : {r['action']}")
    print(f"  Channel: {r['channel']}")
    print(f"  Goal   : {r['goal']}")
    print(f"  Measure: {r['kpi']}")
    print(f"  Success counts as: {r['what_counts_as_success']}")
    print(f"  Assumed success rate: {r['rate_low']:.0%} / {r['rate_base']:.0%} / {r['rate_high']:.0%} (low / base / high)")
    print(f"  Worth about {r['value_per_success']:,.0f} pounds per success")
    print(f"  Estimated value: {r['value_low']:,.0f} / {r['value_base']:,.0f} / {r['value_high']:,.0f} pounds")

lo, ba, hi = out["value_low"].sum(), out["value_base"].sum(), out["value_high"].sum()
print("\n=== ALL SEGMENTS TOGETHER ===")
print(f"Estimated extra revenue: {lo:,.0f} / {ba:,.0f} / {hi:,.0f} pounds (low / base / high)")
print(f"That is {lo / total_revenue:.1%} / {ba / total_revenue:.1%} / {hi / total_revenue:.1%} of the {total_revenue:,.0f} pounds in the data.")
print("\nSaved: data/clean/campaign_plan.csv")
