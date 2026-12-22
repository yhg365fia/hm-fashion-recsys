CREATE OR REPLACE TABLE clean.transactions AS
SELECT
  t_dat,
  customer_id,
  article_id,
  sales_channel_id,
  COUNT(*)   AS qty,
  AVG(price) AS price
FROM raw.transactions
GROUP BY t_dat, customer_id, article_id, sales_channel_id;