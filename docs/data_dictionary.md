Data dictionary



\*transactions\_clean.csv has one row for each product on an invoice. The columns are InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID and Country, all from the original file, plus Revenue, which I added as Quantity times UnitPrice. This file is not included in the repository because of its size. It is created by running notebooks/01\_clean.py and then notebooks/02\_fix\_orders.py with the word apply, and the later scripts read it.



\*rfm\_customers.csv has one row for each of the 4,324 customers.

recency is the number of days since the customer's last order, counted from 10 December 2011. A lower number means a more recent customer.

frequency is the number of separate invoices the customer placed.

monetary is the total amount the customer spent, in pounds.

R, F and M are scores from 1 to 5 for each of those, where 5 is best.

segment is the group I put the customer in. The rules are in assumptions.md.



\*segment\_profile.csv and campaign\_plan.csv are small summary tables with one row for each segment. They describe a typical customer in the group and my estimate of what its campaign is worth.



The data has no costs, so everything here is revenue, not profit.

