-- analytics/03_sales_by_state.sql
SELECT
  COALESCE(State, 'Unknown') AS state,
  SUM(sales)                 AS total_sales,
  SUM(quantity)              AS total_quantity,
  COUNT(*)                   AS rows
FROM fact_sales
GROUP BY State
ORDER BY total_sales DESC
LIMIT 20;
