import duckdb
csv = "read_csv_auto('data/transactions_train.csv', types={'article_id':'VARCHAR'})"

duckdb.sql(f"SELECT * FROM {csv} LIMIT 5").show(max_width=10000, max_col_width=20)
duckdb.sql(f"DESCRIBE SELECT * FROM {csv}").show(max_width=10000, max_col_width=20)
duckdb.sql(f"SUMMARIZE SELECT * FROM {csv}").show(max_width=10000, max_col_width=20)

import duckdb

W = dict(max_width=10000, max_col_width=20)
art  = "read_csv_auto('data/articles.csv', types={'article_id':'VARCHAR'})"
cust = "read_csv_auto('data/customers.csv')"

# ── articles ──
duckdb.sql(f"SELECT * FROM {art} LIMIT 5").show(**W)
duckdb.sql(f"DESCRIBE SELECT * FROM {art}").show(**W)
duckdb.sql(f"SUMMARIZE SELECT * FROM {art}").show(**W)

# ── customers ──
duckdb.sql(f"SELECT * FROM {cust} LIMIT 5").show(**W)
duckdb.sql(f"DESCRIBE SELECT * FROM {cust}").show(**W)
duckdb.sql(f"SUMMARIZE SELECT * FROM {cust}").show(**W)

