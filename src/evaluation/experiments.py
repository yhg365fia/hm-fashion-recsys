"""실험 점수를 DuckDB의 experiments 표에 저장한다."""
from datetime import datetime

from src.db import PROJECT_ROOT, connect

CREATE_SQL_PATH = PROJECT_ROOT / "sql" / "experiments.sql"

# [빈칸 6] 점수 한 줄을 표에 넣는 SQL
#   생각할 것
#   - 표에 새 줄을 넣는 SQL 명령어는 무엇일까?
#   - 같은 실험을 같은 기간으로 다시 돌리면 줄이 두 개가 될까? 새 점수로 바꾸려면?
#   - 값은 아래 make_row가 만든 딕셔너리에서 온다. SQL 안에서 그 값의 자리는 어떻게 표시할까?
#     (popularity.py에서 날짜를 넣을 때 쓴 방법과 같다)
SAVE_SQL = """
____
"""


def load_create_sql():
    sql = CREATE_SQL_PATH.read_text(encoding="utf-8")
    if "____" in sql:
        raise RuntimeError("sql/experiments.sql에 아직 빈칸(____)이 있어요. 채운 다음 저장할 수 있어요.")
    if "____" in SAVE_SQL:
        raise RuntimeError("src/evaluation/experiments.py의 SAVE_SQL이 아직 빈칸이에요. 채운 다음 저장할 수 있어요.")
    return sql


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


def save_rows(rows):
    """저장하는 동안만 쓰기로 DB를 연다. 읽기 연결을 닫은 다음에 불러야 한다."""
    create_sql = load_create_sql()
    with connect(read_only=False) as con:
        con.execute(create_sql)
        for row in rows:
            con.execute(SAVE_SQL, row)
            print(f"저장 완료: {row['experiment']} / {row['period']}")
