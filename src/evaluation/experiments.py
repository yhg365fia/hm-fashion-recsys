"""실험 점수를 DuckDB의 experiments 표에 저장한다."""
from datetime import datetime

from src.db import PROJECT_ROOT, connect

CREATE_SQL_PATH = PROJECT_ROOT / "sql" / "experiments.sql"

# 같은 experiment + period가 이미 있으면 새 점수로 덮어쓴다.
# VALUES의 순서는 sql/experiments.sql의 칸 순서와 같아야 한다.
SAVE_SQL = """
INSERT OR REPLACE INTO experiments
VALUES (
  $experiment, $period, $change_note,
  $map, $ndcg, $precision, $recall, $hit_rate,
  $n_customers, $run_at
)
"""


def make_row(experiment, period, change_note, scores, n_customers=None):
    """scores에 없는 지표는 비워둔다(NULL). 캐글은 MAP@12만 알려준다."""
    return {
        "experiment": experiment,
        "period": period,
        "change_note": change_note,
        "map": scores.get("MAP@12"),
        "ndcg": scores.get("NDCG@12"),
        "precision": scores.get("Precision@12"),
        "recall": scores.get("Recall@12"),
        "hit_rate": scores.get("HitRate@12"),
        "n_customers": n_customers,
        "run_at": datetime.now().replace(microsecond=0),
    }


def save_row(row):
    """점수 한 줄을 저장한다. 저장하는 동안만 쓰기로 DB를 연다. 읽기 연결을 닫은 다음에 불러야 한다."""
    create_sql = CREATE_SQL_PATH.read_text(encoding="utf-8")
    with connect(read_only=False) as con:
        con.execute(create_sql)
        con.execute(SAVE_SQL, row)
    print(f"저장 완료: {row['experiment']} / {row['period']}")
