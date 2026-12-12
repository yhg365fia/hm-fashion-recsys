-- 01_raw: CSV → raw 적재 (2026-12-11, eda.ipynb에서 실행한 코드 그대로)
-- 실행 위치: 프로젝트 루트 (DB: db/hm.duckdb)
-- article_id는 앞자리 0 보존을 위해 VARCHAR로 고정

CREATE OR REPLACE TABLE transactions AS
SELECT * FROM read_csv_auto('data/transactions_train.csv',
       types={'article_id': 'VARCHAR'});

CREATE OR REPLACE TABLE articles AS
SELECT * FROM read_csv_auto('data/articles.csv',
       types={'article_id': 'VARCHAR'});

CREATE OR REPLACE TABLE customers AS
SELECT * FROM read_csv_auto('data/customers.csv');

-- 적재 후 행 수 확인
SELECT 'transactions' AS t, COUNT(*) AS n FROM transactions
UNION ALL SELECT 'articles',  COUNT(*) FROM articles
UNION ALL SELECT 'customers', COUNT(*) FROM customers;
