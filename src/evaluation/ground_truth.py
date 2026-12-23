"""Evaluation: 목표 주에 고객이 실제로 산 상품(정답)을 가져온다."""
from src.db import run_sql
from src.evaluation.periods import PERIODS, get_target_week

# DISTINCT: 같은 고객이 같은 상품을 그 주에 여러 번 사도 정답은 1개
# >= 시작일, < 끝 다음 날: fold3이면 9/16부터 9/22까지
# 그 주에 아무것도 안 산 고객은 결과에 없다. 그래서 채점에서도 빠진다.
TRUTH_SQL = """
SELECT DISTINCT
  customer_id,
  article_id
FROM clean.transactions
WHERE t_dat >= $target_start
  AND t_dat < $target_end
"""


def load_ground_truth(con, period):
    """기간 하나의 정답. 예) load_ground_truth(con, "fold1")

    결과 컬럼: customer_id, article_id (고객이 산 상품 하나가 한 행)
    """
    target_start, target_end = get_target_week(period)
    return run_sql(con, TRUTH_SQL, {
        "target_start": target_start,
        "target_end": target_end,
    })


def load_all_ground_truths(con):
    """fold 1~3과 백테스트 3주의 정답을 {기간 이름: 정답} 으로 돌려준다."""
    return {period: load_ground_truth(con, period) for period in PERIODS}
