RFM Customer Segmentation: who are our best customers, and what should each group receive?



The problem:-

An online gift shop sends the same email to every customer. I was asked to find who the best customers are, who is slipping away, and what each group should get.



What I found:-

\->I sorted 4,324 customers into six groups using how recently they bought, how often, and how much they spent.

\->The 814 Champions are 19 percent of customers but bring in 64 percent of revenue.

\->The 1,343 Lost or Hibernating customers are 31 percent of customers but only 8 percent of revenue.

\->The 387 At Risk customers spend close to Loyal customers but have not ordered for about four months. They are            the group worth rescuing.



What I would do:-

Protect Champions with early access and no discounts, send At Risk customers a win back offer, and stop spending on Lost customers after one last email. If the campaigns work as I assume, the value is about 336K pounds, with a range of 165K to 507K. These success rates are my own assumptions, not results, and each campaign should be tested against a group that receives nothing.



One problem I caught:-

My first results showed a single product earning 168K in a group that normally spends about 800. It was a bulk order that had been cancelled, and my first cleaning step still counted it. After matching cancellations to the orders they reversed, I removed 447K of false revenue.



Data and method:-

UCI Online Retail, 541,909 rows from 2010 to 2011. The raw file and the large cleaned files are not in this repository because of their size. To reproduce the results, download the dataset from https://archive.ics.uci.edu/dataset/352/online+retail, put the Excel file in data/raw, and run the scripts in the notebooks folder in order, from the project folder. Run 02\_fix\_orders.py with the word apply after it. The results are shown in a three page Power BI report in the dashboard folder. Details are in docs/cleaning\_log.md.



Limits:-

It covers only one year, and partial returns are still counted as full sales.

