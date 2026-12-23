"""Server: Kaggle 제출 파일을 만들고 검증한다."""
from src.db import PROJECT_ROOT, run_sql

# 제출 파일은 항상 이 폴더에 저장한다 (용량이 커서 .gitignore에 넣어둠)
SUBMISSION_DIR = PROJECT_ROOT / "submission"

N_CUSTOMERS = 1_371_980  # sample_submission.csv의 고객 수

# 지난주에 산 고객만이 아니라 전체 고객이 제출 파일에 있어야 한다
CUSTOMERS_SQL = """
SELECT customer_id
FROM clean.customers
"""


def load_all_customers(con):
    return run_sql(con, CUSTOMERS_SQL)["customer_id"]


def build_submission(recommendations):
    """items 리스트를 '상품1 상품2 ...' 문자열로 바꾼다."""
    return recommendations.assign(
        prediction=recommendations["items"].map(" ".join)
    )[["customer_id", "prediction"]]


def validate_submission(submission, n_customers=N_CUSTOMERS, k=12):
    """문제가 있으면 저장하기 전에 멈춘다."""
    if list(submission.columns) != ["customer_id", "prediction"]:
        raise ValueError(f"컬럼이 달라요: {list(submission.columns)}")
    if submission["customer_id"].duplicated().any():
        raise ValueError("중복된 고객이 있어요")
    if len(submission) != n_customers:
        raise ValueError(f"고객 수가 달라요: {len(submission):,} (기대값 {n_customers:,})")

    # 같은 추천 문자열은 한 번만 검사한다
    for prediction in submission["prediction"].unique():
        items = prediction.split(" ")
        if len(items) != k:
            raise ValueError(f"상품이 {k}개가 아니에요: {prediction}")
        if len(set(items)) != len(items):
            raise ValueError(f"같은 상품이 두 번 들어갔어요: {prediction}")
        if any(len(item) != 10 or not item.isdigit() for item in items):
            raise ValueError(f"article_id가 10자리 숫자가 아니에요: {prediction}")


def get_submission_path(name):
    """제출 이름을 파일 경로로 바꾼다. 예) "popularity_1w" -> submission/popularity_1w.csv"""
    path = SUBMISSION_DIR / f"{name}.csv"
    if path.exists():
        raise FileExistsError(f"같은 이름의 제출 파일이 이미 있어요. 다른 이름을 써주세요: {path}")
    return path


def save_submission(submission, path, n_customers=N_CUSTOMERS):
    validate_submission(submission, n_customers=n_customers)
    path.parent.mkdir(exist_ok=True)
    submission.to_csv(path, index=False)
