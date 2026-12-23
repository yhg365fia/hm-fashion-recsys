"""Server: 고객마다 추천 리스트를 붙인다."""
import pandas as pd


def recommend_same_items(customer_ids, ranked_items, k=12):
    """베이스라인은 개인화가 없어서 모든 고객이 같은 k개를 받는다.

    결과 컬럼: customer_id, items(리스트)
    """
    top_k = ranked_items[:k]
    return pd.DataFrame({
        "customer_id": list(customer_ids),
        "items": [top_k] * len(customer_ids),
    })
