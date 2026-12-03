# RFM Customer Segmentation

**Who are the best customers, and what should each group receive?**

![Dashboard](dashboard/screenshots/page1.png)

**In short:** I scored 4,324 customers of an online gift shop on recency, frequency and spend and grouped them into six segments. A small group (19 percent of customers) brings in 64 percent of revenue, so each segment gets a different action. I also found and fixed a cancelled bulk order that inflated revenue by 447K.

**Tools:** Python (pandas), SQLite, Power BI

## The problem

I framed this as a marketing question for an online gift shop that sends the same email to every customer. Who are the best customers, who is slipping away, and what should each group get?

## What I found

- Every customer is scored from 1 to 5 on recency, frequency and spend. The six segments are defined by recency and frequency. Spend is used to size and profile each group.
- The 814 Champions are 19 percent of customers but bring in 64 percent of revenue.
- The 1,343 Lost or Hibernating customers are 31 percent of customers but only 7.6 percent of revenue.
- The 387 At Risk customers spend close to Loyal customers but have not ordered for about four months. They are the group worth rescuing.

## What I would do

Protect Champions with early access and no discounts, send At Risk customers a win back offer, and stop spending on Lost customers after one last email.

If the campaigns work as I assume, the value is about 336K pounds, with a range of 165K to 507K. These success rates are my own assumptions, not results, and each campaign should be tested against a group that receives nothing.

Most of the 336K comes from Champions (115K) and Loyal customers (132K), which together are 73 percent of it, so it is the optimistic end. At Risk is valued conservatively at 12.6K, which is one extra order per recovered customer. I treat 336K as an illustrative size, not a forecast.

## One problem I caught

My first results showed a single product earning 168K in a group that normally spends about 800. It was a bulk order that had been cancelled, and my first cleaning step still counted it. After matching cancellations to the orders they reversed, I removed 447K of false revenue.

## Data and method

UCI Online Retail, 541,909 rows from 2010 to 2011. The raw file and the large cleaned files are not in this repository because of their size.

To reproduce the results:

1. Download the dataset from https://archive.ics.uci.edu/dataset/352/online+retail and put the Excel file in `data/raw` (keep the file name `Online Retail.xlsx`).
2. Install the requirements: `pip install -r requirements.txt`
3. From the project folder run `python notebooks/01_clean.py`, then `python notebooks/02_fix_orders.py apply`.
4. Run `03_rfm.py`, `04_profile.py` and `05_campaign_plan.py` in the same folder, in that order.

The results are shown in a three page Power BI report in the `dashboard` folder. Details are in `docs/cleaning_log.md`.

## Limits

- It covers only one year, so I cannot tell seasonal buyers apart from lost ones.
- Partial returns are still counted as full sales.
- There is no cost data, so this is about revenue, not profit.
- Customers with the same recency are split into different scores by row order.
