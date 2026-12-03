import sys, os, sqlite3
import pandas as pd
from collections import defaultdict

APPLY = len(sys.argv) > 1 and sys.argv[1] == "apply"
CLEAN = "data/clean/transactions_clean.csv"
BACKUP = "data/clean/transactions_before_fix.csv"
NONPROD = ["POST", "DOT", "M", "D", "S", "B", "CRUK", "BANK CHARGES", "AMAZONFEE", "C2"]

src = BACKUP if os.path.exists(BACKUP) else CLEAN
tx = pd.read_csv(src, parse_dates=["InvoiceDate"], dtype={"InvoiceNo": str, "StockCode": str})
print("Rows now:", f"{len(tx):,}", "| revenue", f"{tx['Revenue'].sum():,.0f}")

print("Reading the raw Excel file, about a minute...")
raw = pd.read_excel("data/raw/Online Retail.xlsx", dtype={"InvoiceNo": str, "StockCode": str})
canc = raw[raw["InvoiceNo"].str.upper().str.startswith("C") & raw["CustomerID"].notna() & (raw["Quantity"] < 0)].copy()
canc["CustomerID"] = canc["CustomerID"].astype(int)
canc["qty"] = -canc["Quantity"]
canc = canc.sort_values("InvoiceDate")

# purchases that could be matched by a cancellation
cand = defaultdict(list)
for r in tx.itertuples():
    cand[(r.CustomerID, r.StockCode, r.Quantity)].append((r.InvoiceDate, r.Index))
for k in cand:
    cand[k].sort()

used = set()
for c in canc.itertuples():
    options = [x for x in cand.get((c.CustomerID, c.StockCode, c.qty), [])
               if x[0] <= c.InvoiceDate and x[1] not in used]
    if options:
        used.add(options[-1][1])
reversed_rows = tx.loc[sorted(used)]

nonprod_rows = tx[tx["StockCode"].str.upper().isin(NONPROD) & ~tx.index.isin(used)]

print("\n=== PURCHASES THAT WERE LATER CANCELLED IN FULL ===")
print("Rows:", f"{len(reversed_rows):,}", "| revenue", f"{reversed_rows['Revenue'].sum():,.0f}")
print("Five biggest:")
print(reversed_rows.sort_values("Revenue", ascending=False).head(5)[
    ["CustomerID", "InvoiceNo", "InvoiceDate", "Description", "Quantity", "Revenue"]].to_string(index=False))

print("\n=== LINES THAT ARE NOT PRODUCTS (postage, manual entries, fees) ===")
print("Rows:", f"{len(nonprod_rows):,}", "| revenue", f"{nonprod_rows['Revenue'].sum():,.0f}")
print(nonprod_rows.groupby("StockCode")["Revenue"].agg(["count", "sum"]).round(0).to_string())

if not APPLY:
    print("\nDRY RUN: nothing was changed.")
    print("To apply the fix, run: python notebooks\\02_fix_orders.py apply")
    sys.exit()

if not os.path.exists(BACKUP):
    tx.to_csv(BACKUP, index=False)
out = tx.drop(index=list(used) + list(nonprod_rows.index))
out.to_csv(CLEAN, index=False)

db = out.copy()
db["InvoiceDate"] = db["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
with sqlite3.connect("data/clean/retail.db") as con:
    db.to_sql("transactions", con, if_exists="replace", index=False)

note = (f"\n\nI removed {len(reversed_rows):,} purchase rows that were reversed by a later cancellation "
        f"of the same product and quantity by the same customer, worth {reversed_rows['Revenue'].sum():,.0f} pounds. "
        f"I removed {len(nonprod_rows):,} rows that are not products, such as postage, manual entries and fees, "
        f"worth {nonprod_rows['Revenue'].sum():,.0f} pounds. After this the data has {len(out):,} rows, "
        f"{out['CustomerID'].nunique():,} customers and revenue of {out['Revenue'].sum():,.0f} pounds.\n")
log = open("docs/cleaning_log.md", encoding="utf-8").read()
if "reversed by a later cancellation" not in log:
    with open("docs/cleaning_log.md", "a", encoding="utf-8") as f:
        f.write(note)

print("\nFIX APPLIED. Rows:", f"{len(out):,}", "| customers:", f"{out['CustomerID'].nunique():,}",
      "| revenue:", f"{out['Revenue'].sum():,.0f}")
print("The original is kept in data/clean/transactions_before_fix.csv. The cleaning log has been updated.")
