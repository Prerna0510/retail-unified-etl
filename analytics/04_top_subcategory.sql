-- analytics/04_top_subcategory.sql
SELECT
  COALESCE("Sub-Category",'Unknown') AS sub_category,
  SUM(sales)                           AS total_sales,
  SUM(quantity)                        AS total_quantity,
  COUNT(*)                             AS rows
FROM fact_sales
GROUP BY "Sub-Category"
ORDER BY total_sales DESC
LIMIT 20;
