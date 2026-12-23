"""DuckDB 연결과 SQL 실행."""
from pathlib import Path

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "db" / "hm.duckdb"


def connect(path=DB_PATH, read_only=True):
    """기본은 읽기 전용이다. 추천 코드가 실수로 테이블을 바꾸지 못하게 하려고."""
    try:
        return duckdb.connect(str(path), read_only=read_only)
    except duckdb.IOException as e:
        raise RuntimeError(
            f"DB를 열지 못했어요: {path}\n"
            "노트북이 같은 DB를 열고 있다면 con.close()를 하거나 커널을 끄고 다시 실행해 보세요."
        ) from e


def run_sql(con, sql, params=None):
    """SQL을 실행해서 DataFrame으로 돌려준다. params는 SQL 안의 $이름 자리에 들어간다."""
    return con.execute(sql, params or {}).df()
