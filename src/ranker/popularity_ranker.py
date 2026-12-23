"""Ranker: 후보를 산 고객 수가 많은 순서로 세운다. 모델은 아직 없다."""


def rank_by_buyers(candidates):
    """1등부터 순서대로 article_id 리스트를 돌려준다."""
    # 산 고객 수가 같으면 article_id가 작은 것부터 (실행할 때마다 결과가 같도록)
    ranked = candidates.sort_values(["buyers", "article_id"], ascending=[False, True])
    return ranked["article_id"].tolist()
