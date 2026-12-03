import pandas as pd, sqlite3

RAW = "data/raw/Online Retail.xlsx"
print("Reading the Excel file, this can take up to a minute...")
df = pd.read_excel(RAW, dtype={"InvoiceNo": str, "StockCode": str})

# ---------- PROFILE ----------
print("\nRows and columns:", df.shape)
print("\nMissing values per column:")
print(df.isna().sum())
print("\nFirst and last invoice:", df["InvoiceDate"].min(), "to", df["InvoiceDate"].max())

start_rows = len(df)
log = []

# ---------- CLEAN ----------
# 1. rows with no customer ID
n = int(df["CustomerID"].isna().sum())
df = df[df["CustomerID"].notna()].copy()
log.append(f"I removed {n:,} rows that had no customer ID, because they cannot be linked to a person.")

# 2. cancelled invoices (invoice number starts with C)
cancelled = df["InvoiceNo"].str.upper().str.startswith("C")
n = int(cancelled.sum())
df = df[~cancelled].copy()
log.append(f"I removed {n:,} rows that belong to cancelled invoices, which start with the letter C.")

# 3. zero or negative quantity or price
bad = (df["Quantity"] <= 0) | (df["UnitPrice"] <= 0)
n = int(bad.sum())
df = df[~bad].copy()
log.append(f"I removed {n:,} rows with a quantity or unit price of zero or less.")

# 4. exact duplicate lines
n = int(df.duplicated().sum())
df = df.drop_duplicates().copy()
log.append(f"I removed {n:,} rows that were exact copies of another row.")

# 5. types and revenue
df["CustomerID"] = df["CustomerID"].astype(int)
df["Revenue"] = df["Quantity"] * df["UnitPrice"]
log.append("I added a Revenue column, which is quantity times unit price.")

# ---------- SUMMARY ----------
snapshot = df["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)
customers = df["CustomerID"].nunique()
orders = df["InvoiceNo"].nunique()
revenue = df["Revenue"].sum()
uk_share = (df.loc[df["Country"] == "United Kingdom", "Revenue"].sum() / revenue) * 100

summary = (
    f"I started with {start_rows:,} rows and ended with {len(df):,}. "
    f"The clean data has {customers:,} customers, {orders:,} orders and total revenue of {revenue:,.0f} pounds. "
    f"About {uk_share:.0f} percent of revenue comes from the United Kingdom. "
    f"For recency I will treat {snapshot.date()} as today, which is the day after the last order."
)

# ---------- SAVE ----------
df.to_csv("data/clean/transactions_clean.csv", index=False)
out = df.copy()
out["InvoiceDate"] = out["InvoiceDate"].dt.strftime("%Y-%m-%d %H:%M:%S")
with sqlite3.connect("data/clean/retail.db") as con:
    out.to_sql("transactions", con, if_exists="replace", index=False)

with open("docs/cleaning_log.md", "w", encoding="utf-8") as f:
    f.write("Cleaning log\n\n" + "\n\n".join(log) + "\n\n" + summary + "\n")

print("\n=== CLEANING LOG ===")
for line in log:
    print(line)
print("\n" + summary)
print("\nSaved: data/clean/transactions_clean.csv, data/clean/retail.db (table transactions), docs/cleaning_log.md")
