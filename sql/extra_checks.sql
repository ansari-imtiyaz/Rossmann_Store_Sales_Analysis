-- D1. Impossible values
SELECT SUM(Open = '0' AND CAST(Sales AS INTEGER) > 0) AS closed_with_sales,
       SUM(CAST(Sales AS INTEGER) > 0 AND CAST(Customers AS INTEGER) = 0) AS sales_without_customers
FROM train;

-- D2. January to July, only stores with data in all seven months of both years
WITH m AS (
  SELECT Store, strftime('%Y', Date) AS yr, SUM(Sales) AS sales,
         COUNT(DISTINCT strftime('%m', Date)) AS months
  FROM sales_clean
  WHERE strftime('%m', Date) <= '07' AND strftime('%Y', Date) IN ('2013', '2015')
  GROUP BY Store, yr),
same AS (SELECT Store FROM m WHERE months = 7 GROUP BY Store HAVING COUNT(*) = 2)
SELECT yr, COUNT(*) AS stores, SUM(sales) AS total_sales
FROM m WHERE Store IN (SELECT Store FROM same) GROUP BY yr;

-- D3. Weekday and promo together
SELECT weekday, Promo, COUNT(*) AS store_days, ROUND(AVG(Sales)) AS avg_sales
FROM sales_clean WHERE weekday BETWEEN 1 AND 5 GROUP BY weekday, Promo;

-- D4. Promo difference by store type
SELECT StoreType,
       ROUND(100.0 * (AVG(CASE WHEN Promo = 1 THEN Sales END) /
                      AVG(CASE WHEN Promo = 0 THEN Sales END) - 1), 1) AS promo_difference_pct
FROM sales_clean WHERE weekday BETWEEN 1 AND 5 GROUP BY StoreType;

-- D5. Customers and spending by store type
SELECT StoreType, ROUND(AVG(Customers)) AS avg_customers,
       ROUND(1.0 * SUM(Sales) / SUM(Customers), 2) AS sales_per_customer
FROM sales_clean GROUP BY StoreType;

-- D6. Holidays
SELECT StateHoliday, SchoolHoliday, COUNT(*) AS open_days,
       ROUND(AVG(CAST(Sales AS INTEGER))) AS avg_sales
FROM train WHERE Open = '1' AND CAST(Sales AS INTEGER) > 0
GROUP BY StateHoliday, SchoolHoliday;