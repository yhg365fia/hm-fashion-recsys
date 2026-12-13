-- 01_raw: CSV → raw 적재
-- 실행 위치: 프로젝트 루트 (DB: db/hm.duckdb)
-- article_id는 앞자리 0 보존을 위해 VARCHAR로 고정

CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS clean;
CREATE SCHEMA IF NOT EXISTS features;

CREATE OR REPLACE TABLE raw.transactions AS
SELECT * FROM read_csv_auto('data/transactions_train.csv',
       types={'article_id': 'VARCHAR'});

CREATE OR REPLACE TABLE raw.articles AS
SELECT * FROM read_csv_auto('data/articles.csv',
       types={'article_id': 'VARCHAR'});

CREATE OR REPLACE TABLE raw.customers AS
SELECT * FROM read_csv_auto('data/customers.csv');

-- 적재 후 행 수 확인
SELECT 'transactions' AS t, COUNT(*) AS n FROM raw.transactions
UNION ALL SELECT 'articles',  COUNT(*) FROM raw.articles
UNION ALL SELECT 'customers', COUNT(*) FROM raw.customers;