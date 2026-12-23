"""검증 기간을 한곳에서 관리한다. 목표 주는 시작일부터 7일이다."""
from datetime import date, timedelta

# 기간 이름: 목표 주의 시작일
PERIODS = {
    "fold1": date(2020, 9, 2),       # 9/2 ~ 9/8
    "fold2": date(2020, 9, 9),       # 9/9 ~ 9/15
    "fold3": date(2020, 9, 16),      # 9/16 ~ 9/22
    "backtest1": date(2019, 9, 9),   # 9/9 ~ 9/15
    "backtest2": date(2019, 9, 16),  # 9/16 ~ 9/22
    "backtest3": date(2019, 9, 23),  # 9/23 ~ 9/29
}

# 제출용 목표 주 (정답 데이터가 없어서 채점은 못 한다)
SUBMISSION_START = date(2020, 9, 23)


def get_target_week(period):
    """기간 이름을 받아 (시작일, 끝 다음 날)을 돌려준다.

    예) "fold3" -> (2020-09-16, 2020-09-23). 9/23은 포함하지 않는다.
    """
    target_start = PERIODS[period]
    return target_start, target_start + timedelta(days=7)
