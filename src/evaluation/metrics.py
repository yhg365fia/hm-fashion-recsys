"""Evaluation: 추천 리스트를 정답과 비교해서 점수를 낸다.

고객 한 명의 점수를 구한 다음, 정답이 있는 고객 전체로 평균낸다.
recommended = 추천 상품 리스트(순서 있음), bought = 실제로 산 상품 집합
"""
from math import log2

import pandas as pd


def average_precision(recommended, bought, k=12):
    # 맞힌 자리마다 "여기까지의 정확도"(hits / rank)를 더하고, 맞힐 수 있는 최대 개수로 나눈다.
    # 아래 순위에서 맞힐수록 나누는 수(rank)가 커져서 점수가 작아진다.
    # 예) 산 상품 2개, 추천의 1등과 3등이 정답: (1/1 + 2/3) / 2 = 0.833
    hits = 0
    total = 0.0
    for rank, item in enumerate(recommended[:k], start=1):
        if item in bought:
            hits += 1
            total += hits / rank
    return total / min(len(bought), k)


def ndcg(recommended, bought, k=12):
    dcg = sum(1 / log2(rank + 1)
              for rank, item in enumerate(recommended[:k], start=1) if item in bought)
    ideal = sum(1 / log2(rank + 1) for rank in range(1, min(len(bought), k) + 1))
    return dcg / ideal


def evaluate(recommendations, truth, k=12):
    """recommendations: customer_id, items / truth: customer_id, article_id

    정답이 있는 고객만 채점한다. 추천을 못 받은 고객은 0점이다.
    """
    items_by_customer = dict(zip(recommendations["customer_id"], recommendations["items"]))
    rows = []
    for customer_id, bought in truth.groupby("customer_id")["article_id"].agg(set).items():
        recommended = items_by_customer.get(customer_id, [])
        hits = len(set(recommended[:k]) & bought)
        rows.append({
            f"MAP@{k}": average_precision(recommended, bought, k),
            f"NDCG@{k}": ndcg(recommended, bought, k),
            f"Precision@{k}": hits / k,
            f"Recall@{k}": hits / len(bought),
            f"HitRate@{k}": float(hits > 0),
        })
    if not rows:
        raise ValueError("정답이 비어 있어요. 기간과 정답 SQL을 확인해 보세요.")
    return pd.DataFrame(rows).mean()
