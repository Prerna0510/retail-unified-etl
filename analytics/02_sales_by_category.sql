-- analytics/02_sales_by_category.sql
SELECT
  COALESCE(Category, 'Unknown') AS category,
  SUM(sales)                    AS total_sales,
  SUM(quantity)                 AS total_quantity,
  COUNT(*)                      AS rows
FROM fact_sales
GROUP BY Category
ORDER BY total_sales DESC
LIMIT 20;
