-- analytics/01_sales_overview.sql
SELECT
  SUM(sales)           AS total_sales,
  COUNT(*)             AS row_count,
  AVG(sales)           AS avg_sale,
  SUM(quantity)        AS total_quantity
FROM fact_sales;
