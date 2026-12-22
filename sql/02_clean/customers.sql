CREATE OR REPLACE TABLE clean.customers AS
SELECT
  customer_id,
  COALESCE(FN, 0)::INT                     AS FN,
  COALESCE(Active, 0)::INT                 AS Active,
  COALESCE(club_member_status, 'UNKNOWN')  AS club_member_status,
  CASE
    WHEN fashion_news_frequency IS NULL  THEN 'UNKNOWN'
    WHEN fashion_news_frequency = 'None' THEN 'NONE'
    ELSE fashion_news_frequency
  END                                      AS fashion_news_frequency,
  age,
  CASE
    WHEN postal_code LIKE '2c29ae653a92%' THEN NULL
    ELSE postal_code
  END                                      AS postal_code
FROM raw.customers;

