# 🛍️ H&M 패션 추천 시스템 (DuckDB 기반)

> DB/SQL 데이터 파이프라인 위에서 **후보 생성 → 랭킹**까지 이어지는 추천 시스템을 직접 설계·구현·실험하는 오프라인 프로젝트

---

## 1. 프로젝트 개요

| 항목 | 내용 |
|---|---|
| 대회 | Kaggle [H&M Personalized Fashion Recommendations](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations) (Late Submission 가능) |
| 문제 | 전체 고객 **1,371,980명** 각각에게, 학습 데이터 종료 직후 7일(2020-09-23 ~ 09-29) 동안 구매할 상품 `article_id` 최대 12개 예측 |
| 문제 유형 | 개인화 Top-K 랭킹 추천 (implicit feedback, 구매 로그) |
| 최종 지표 | **MAP@12** |
| 범위 | 오프라인 실험만 (배포/웹 서빙 없음) |

### 목표
- **DB(DuckDB) + SQL**로 데이터 파이프라인 구성 (raw → clean → feature 레이어)
- **시간 기반 검증** 설계 — 이전 게임 추천 프로젝트의 랜덤 분할 약점 보완
- 원칙: **기본 파이프라인을 끝까지 먼저** 완성(베이스라인 → 후보 → 랭킹 → 제출)한 뒤, 단계별로 개선

---

## 2. 데이터

원본 CSV를 DuckDB `db/hm.duckdb`에 **raw 테이블 그대로** 적재 (`article_id`는 앞자리 0 보존을 위해 `VARCHAR` 지정). 이미지는 사용하지 않음.

| 테이블 | 행 수 | 주요 컬럼 / 특징 |
|---|---|---|
| `transactions_train` | 31,788,324 | `t_dat`(2018-09-20 ~ 2020-09-22), `customer_id`, `article_id`, `price`(정규화 값), `sales_channel_id`(1/2, 약 70%가 2) |
| `articles` | 105,542 (25 cols) | `product_code` = article_id 앞 7자리 · 계층: index_group > index > section/department > product_type > product > article · id/name 쌍 컬럼 · 색상 3단계 |
| `customers` | 1,371,980 (7 cols) | `FN`/`Active` 약 65% null · `age` 16~99 (중앙값 32) · club/뉴스 수신 상태 · postal_code |

> 상세 프로파일: EDA 노트북 `eda.ipynb`

---

## 3. 평가 지표

| 구분 | 지표 |
|---|---|
| 최종 (대회 기준) | **MAP@12** |
| 보조 | NDCG@12 |
| 분석용 | Precision@12, Recall@12, HitRate@12 |
| 후보 생성 단계 | Recall@100 (예정) |
| 후순위 (beyond-accuracy) | Coverage, 인기 편향, Diversity (예정) |

---

## 4. 설계 단계 & 진행 상황

| # | 단계 | 내용 | 상태 |
|---|---|---|---|
| 1 | 환경 세팅 | 폴더 구조, 가상환경, 데이터 다운로드 | ✅ 완료 |
| 2 | DB 설계·운영 | 목적 / 개념 / 논리 설계 → 레이어·물리 설계, 키 검증 | 🔄 진행 중 (목적·개념·논리 완료) |
| 3 | EDA | SQL + 노트북 탐색 | ⏳ 예정 |
| 4 | 가벼운 전처리 | clean 레이어(뷰/테이블)로 구성 | ⏳ 예정 |
| 5 | 검증 설계 + 베이스라인 | 마지막 1주 시간 분할, MAP@12 함수, 인기도 베이스라인 제출 | ⏳ 예정 |
| 6 | 후보 생성 | 여러 후보 소스, Recall@100 | ⏳ 예정 |
| 7 | 피처 + 랭커 | 랭킹 모델 (LightGBM 예정), MAP@12 | ⏳ 예정 |
| 8 | 실험·개선 | Ablation, 세그먼트별 분석 | ⏳ 예정 |

---

## 5. DB 설계 (현재까지)

- **스타형 스키마**: `transactions` = Fact, `customers` / `articles` = Dimension
- **관계**: `customers` 1 ─ 0..N `transactions` N..0 ─ 1 `articles` (둘 다 비식별 관계)
- **키**: `customer_id`, `article_id` 자연키 PK · `transactions`는 대리키 `txn_id` (예정)
- **레이어**: `raw`(원본 그대로) → `clean`(정제, PK/FK 선언) → `feature`(학습용)

```text
customers (PK customer_id) ──1:N──▶ transactions (txn_id, t_dat, customer_id, article_id, price, sales_channel_id)
articles  (PK article_id)  ──1:N──▶ transactions
```

---

## 6. 기술 스택

| 영역 | 사용 |
|---|---|
| 언어 | Python 3.13 |
| DB | DuckDB |
| 데이터 처리 | pandas, pyarrow, numpy |
| 모델 | scikit-learn, LightGBM (예정) |
| 실험/분석 | Jupyter, matplotlib |

---

## 7. 폴더 구조

```text
recsys-db-project/
├── data/                 # 원본 CSV (gitignore)
├── db/                   # hm.duckdb (gitignore)
├── docs/
│   ├── daily/            # 일일 회고 (Day01.md ...)
│   ├── EDA.md
│   ├── Preprocessing.md
│   ├── Feature_Engineering.md
│   ├── Modeling.md
│   └── Evaluation.md
├── notebooks/            # 실험 노트북 (예정)
├── sql/                  # SQL 스크립트 (예정)
├── src/                  # 파이프라인 코드 (예정)
├── eda.ipynb             # 초기 EDA
├── main.py               # 데이터 확인용 스크립트
├── requirements.txt
└── README.md
```

> `data/`, `db/` 내용물과 `*.duckdb`는 `.gitignore`로 제외됨

---

## 8. 진행 기록

- 일일 기록: [`docs/daily/`](docs/daily/) — [Day01](docs/daily/Day01.md)
