"""Collector: 목표 주 직전 7일 동안 산 고객이 가장 많은 상품 12개를 고른다."""
from datetime import timedelta

from src.db import run_sql

# COUNT(DISTINCT customer_id): 한 고객이 같은 상품을 여러 번 사도 1명으로 센다
# >= 7일 전, < 목표 주 시작일: fold3이면 9/9부터 9/15까지 (9/16부터는 정답이라 쓰면 안 된다)
# 산 고객 수가 같으면 article_id가 작은 상품이 먼저
POPULAR_SQL = """
SELECT
  article_id,
  COUNT(DISTINCT customer_id) AS buyers
FROM clean.transactions
WHERE t_dat >= $window_start
  AND t_dat < $target_start
GROUP BY article_id
ORDER BY buyers DESC, article_id
LIMIT $k
"""


def collect_popular(con, target_start, days=7, k=12):
    """결과 컬럼: article_id, buyers"""
    return run_sql(con, POPULAR_SQL, {
        "window_start": target_start - timedelta(days=days),
        "target_start": target_start,
        "k": k,
    })
