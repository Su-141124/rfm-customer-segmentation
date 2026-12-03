Cleaning log:-



I removed 135,080 rows that had no customer ID, because they cannot be linked to a person.

I removed 8,905 rows that belong to cancelled invoices, which start with the letter C.

I removed 40 rows with a quantity or unit price of zero or less.

I removed 5,192 rows that were exact copies of another row.

I added a Revenue column, which is quantity times unit price.

I started with 541,909 rows and ended with 392,692. The clean data has 4,338 customers, 18,532 orders and total revenue of 8,887,209 pounds. About 82% of revenue comes from the United Kingdom. For recency I will treat 2011/12/10 as today, which is the day after the last order.

I removed 2,886 purchase rows that were reversed by a later cancellation of the same product and quantity by the same customer, worth 447,236 pounds. I removed 1,475 rows that are not products, such as postage, manual entries and fees, worth 130,905 pounds. After this the data has 388,331 rows, 4,324 customers and revenue of 8,309,068 pounds.

