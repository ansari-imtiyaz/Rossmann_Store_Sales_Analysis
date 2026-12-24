-- Rossmann store sales (SQLite). Import train.csv as table "train" and store.csv as table "store".

-- A. UNDERSTAND THE DATA ------------------------------------------------
-- A1. Size and period
SELECT COUNT(*) AS rows_, COUNT(DISTINCT Store) AS stores, MIN(Date) AS first_day, MAX(Date) AS last_day
FROM train;

-- A2. Duplicate store-days (expect no rows)
SELECT Store, Date, COUNT(*) AS copies FROM train GROUP BY Store, Date HAVING COUNT(*) > 1;

-- A3. Closed days, and open days with no sales
SELECT SUM(CAST(Open AS INTEGER) = 0) AS closed_days,
       SUM(CAST(Open AS INTEGER) = 1 AND CAST(Sales AS INTEGER) = 0) AS open_but_no_sales
FROM train;

-- A4. Missing values in the store table
SELECT SUM(IFNULL(CompetitionDistance, '') = '') AS no_distance,
       SUM(IFNULL(CompetitionOpenSinceYear, '') = '') AS no_competition_year,
       SUM(IFNULL(Promo2SinceYear, '') = '') AS no_promo2_year
FROM store;

-- A5. Stores with fewer days of data than the longest history
WITH days AS (SELECT Store, COUNT(*) AS n FROM train GROUP BY Store)
SELECT COUNT(*) AS stores_with_gaps FROM days WHERE n < (SELECT MAX(n) FROM days);

-- B. CLEAN --------------------------------------------------------------
DROP VIEW IF EXISTS sales_clean;
CREATE VIEW sales_clean AS
SELECT CAST(t.Store AS INTEGER) AS Store, t.Date,
       CAST(t.Sales AS INTEGER) AS Sales, CAST(t.Customers AS INTEGER) AS Customers,
       CAST(t.Promo AS INTEGER) AS Promo,
       CAST(strftime('%w', t.Date) AS INTEGER) AS weekday,   -- 0 = Sunday
       s.StoreType, s.Assortment,
       CAST(NULLIF(s.CompetitionDistance, '') AS REAL) AS CompetitionDistance
FROM train t
JOIN store s ON s.Store = t.Store
WHERE CAST(t.Open AS INTEGER) = 1 AND CAST(t.Sales AS INTEGER) > 0;

-- C. ANALYSE ------------------------------------------------------------
-- C1. Key figures
SELECT SUM(Sales) AS total_sales, ROUND(AVG(Sales)) AS avg_store_day,
       ROUND(1.0 * SUM(Sales) / SUM(Customers), 2) AS sales_per_customer
FROM sales_clean;

-- C2. Monthly trend with change on the previous month
WITH m AS (SELECT strftime('%Y-%m', Date) AS month, SUM(Sales) AS sales FROM sales_clean GROUP BY 1)
SELECT month, sales,
       ROUND(100.0 * (sales - LAG(sales) OVER (ORDER BY month)) / LAG(sales) OVER (ORDER BY month), 1) AS pct_change
FROM m ORDER BY month;

-- C3. Weekday
SELECT weekday, COUNT(*) AS store_days, ROUND(AVG(Sales)) AS avg_sales
FROM sales_clean GROUP BY weekday ORDER BY weekday;

-- C4. Promo compared with no promo, Monday to Friday
SELECT Promo, COUNT(*) AS store_days, ROUND(AVG(Sales)) AS avg_sales,
       ROUND(AVG(Customers)) AS avg_customers, ROUND(1.0 * SUM(Sales) / SUM(Customers), 2) AS per_customer
FROM sales_clean WHERE weekday BETWEEN 1 AND 5 GROUP BY Promo;

-- C5. Store type and assortment
SELECT StoreType, Assortment, COUNT(DISTINCT Store) AS stores, ROUND(AVG(Sales)) AS avg_sales
FROM sales_clean GROUP BY StoreType, Assortment ORDER BY avg_sales DESC;

-- C6. Distance to competitor
SELECT CASE WHEN CompetitionDistance IS NULL THEN 'Unknown'
            WHEN CompetitionDistance <= 1000 THEN '1: up to 1 km'
            WHEN CompetitionDistance <= 5000 THEN '2: 1-5 km'
            WHEN CompetitionDistance <= 10000 THEN '3: 5-10 km'
            ELSE '4: over 10 km' END AS distance_group,
       COUNT(DISTINCT Store) AS stores, ROUND(AVG(Sales)) AS avg_sales
FROM sales_clean GROUP BY 1 ORDER BY 1;

-- C7. Top and bottom 10 stores by average daily sales
WITH r AS (
  SELECT Store, ROUND(AVG(Sales)) AS avg_sales,
         RANK() OVER (ORDER BY AVG(Sales) DESC) AS top_rank,
         RANK() OVER (ORDER BY AVG(Sales)) AS bottom_rank
  FROM sales_clean GROUP BY Store)
SELECT * FROM r WHERE top_rank <= 10 OR bottom_rank <= 10 ORDER BY avg_sales DESC;

-- C8. Which stores gain most on promo days (Monday to Friday)
SELECT Store,
       ROUND(100.0 * (AVG(CASE WHEN Promo = 1 THEN Sales END) /
                      AVG(CASE WHEN Promo = 0 THEN Sales END) - 1), 1) AS promo_difference_pct
FROM sales_clean WHERE weekday BETWEEN 1 AND 5
GROUP BY Store ORDER BY promo_difference_pct DESC LIMIT 20;


-- C9. Number of stores with sales in each month
SELECT strftime('%Y-%m', Date) AS month, COUNT(DISTINCT Store) AS stores
FROM sales_clean GROUP BY month ORDER BY month;