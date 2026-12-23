# 🛍️ H&M 패션 추천 시스템 (DuckDB 기반)

> DB/SQL 데이터 파이프라인 위에서 **후보 생성 → 랭킹 → 추천 선택**까지 이어지는 추천 시스템을 직접 설계·구현·실험하는 오프라인 프로젝트

| 시작 | 예상 기간 |
|---|---|
| 2026-12-10 | ~2027-02-07 목표 (여유 마감 2027-02-14) |

---

## 1. 나의 목표와 목적

1. **DB 중심으로 데이터 다루기**: DB 설계와 SQL로 각 단계에서 DB를 활용·수정·설계하는 법을 익힌다.
2. **베이스라인부터 발전시키는 파이프라인**: 게임 추천과 책에서 쌓은 기본기로 전체 파이프라인을 먼저 만들고 단계별로 발전시킨다.
3. **기본을 세우고 능동적으로 쌓기**: 기준을 먼저 정하고 모든 단계를 그 위에서 쌓는다.
   - 목표 → 설계 → 구현 → 베이스라인 → 개선
   - 실험은 가설과 변경 사항을 정하고 DB(`experiments`)에 기록
   - 매일 회고, 다음 할 일은 스스로 정하기
4. **시계열 경험 활용**: Kaggle에서 다룬 시계열 지식을 추천에 적용한다.
5. **못 푼 문제 직면**: 인기 편향, 다양성, 여러 취향 경쟁, 콜드 스타트, 시간 기반 평가

> 다음 프로젝트: NN·two-tower, API·A/B 테스트

---

## 2. 문제 정의

| 항목 | 내용 |
|---|---|
| 대회 | Kaggle [H&M Personalized Fashion Recommendations](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations) (Late Submission 가능) |
| 문제 | 과거 구매로 **고객별 다음 7일 구매 12개** 예측 (전체 고객 **1,371,980명**, 2020-09-23 ~ 09-29) |
| 문제 유형 | 개인화 Top-K 랭킹 추천 (implicit feedback, 구매 로그) |
| 범위 | 오프라인 배치 실험 (배포는 선택, 아래 운영 규칙 참고) |

### 평가 지표

| 구분 | 지표 |
|---|---|
| 최종 (대회 기준) | **MAP@12** |
| 보조 | NDCG@12 |
| 분석용 | Precision@12, Recall@12, HitRate@12 |
| 후보 생성 단계 | Recall@100 |
| 후반 (beyond-accuracy) | Coverage, 인기 편향, Diversity |

---

## 3. 데이터

원본 CSV를 DuckDB `db/hm.duckdb`에 **raw 테이블 그대로** 적재 (`article_id`는 앞자리 0 보존을 위해 `VARCHAR` 지정). 이미지는 사용하지 않음.

| 테이블 | 행 수 | 주요 컬럼 / 특징 |
|---|---|---|
| `transactions_train` | 31,788,324 | `t_dat`(2018-09-20 ~ 2020-09-22), `customer_id`, `article_id`, `price`(정규화 값), `sales_channel_id`(1/2, 약 70%가 2) |
| `articles` | 105,542 (25 cols) | `product_code` = article_id 앞 7자리 · 계층: index_group > index > section/department > product_type > product > article · id/name 쌍 컬럼 · 색상 3단계 |
| `customers` | 1,371,980 (7 cols) | `FN`/`Active` 약 65% null · `age` 16~99 (중앙값 32) · club/뉴스 수신 상태 · postal_code |

> 상세 프로파일: EDA 노트북 `eda.ipynb`

---

## 4. 시스템 설계 (책 4장)

| 부품 | 역할 | 출력 | 폴더 |
|---|---|---|---|
| Collector | 후보 생성 | candidates | `src/collector` |
| Ranker | 피처 + LightGBM | scores | `src/ranker` |
| Server | 12개 선택, 필터, 편향·다양성 조정 | recommendations | `src/server` |
| 평가 | MAP@12 | 점수 | `src/evaluation` |

- 전부 오프라인 배치, Server는 가볍게

### 데이터 레이어 (DuckDB)

DB 안의 데이터를 가공 단계별로 3층으로 나눈다. (재료 원본 → 손질한 재료 → 양념한 재료)

| 층 | 내용 | 예시 |
|---|---|---|
| **raw** | 원본 그대로, 절대 안 건드림 | `raw.transactions`, `raw.articles`, `raw.customers` |
| **clean** | 정리한 데이터 (키 확인, 결측 처리, 컬럼 정리) | `clean.transactions` |
| **features** | 모델에 넣을 계산값 | 고객별 최근 구매 수, 상품별 주간 판매량 |

- raw를 보존하면 전처리를 잘못해도 언제든 처음부터 다시 만들 수 있다.
- 문제가 생기면 어느 층에서 생겼는지 바로 찾을 수 있다.
- 각 층은 DuckDB **스키마**로 나눈다: `raw` / `clean` / `features` (예: `raw.transactions`, `clean.transactions`). `sql/` 폴더 구조와 같다.
- 기존 테이블 3개는 `raw` 스키마로 옮길 예정

### DB 스키마

- **스타형 스키마**: `transactions` = Fact, `customers` / `articles` = Dimension
- **관계**: `customers` 1 ─ 0..N `transactions` N..0 ─ 1 `articles` (둘 다 비식별 관계)
- **키**: `customer_id`, `article_id` 자연키 PK · `transactions`는 대리키 `txn_id` (예정)

```text
customers (PK customer_id) ──1:N──▶ transactions (txn_id, t_dat, customer_id, article_id, price, sales_channel_id)
articles  (PK article_id)  ──1:N──▶ transactions
```

### clean 테이블 구조 (2026-12-22)

```mermaid
erDiagram
    customers ||--o{ transactions : "customer_id"
    articles ||--o{ transactions : "article_id"

    customers {
        VARCHAR customer_id PK "고객 1명 = 1행"
        INT FN "0/1, NULL → 0"
        INT Active "0/1, NULL → 0"
        VARCHAR club_member_status "NULL → UNKNOWN"
        VARCHAR fashion_news_frequency "NULL → UNKNOWN, None → NONE"
        BIGINT age "NULL 약 1.2% 유지"
        VARCHAR postal_code "NULL 120,303 (미입력 추정)"
    }

    transactions {
        DATE t_dat "2018-09-20 ~ 2020-09-22"
        VARCHAR customer_id FK
        VARCHAR article_id FK
        BIGINT sales_channel_id "1 또는 2"
        BIGINT qty "새 컬럼, 묶인 행 수 (최대 570)"
        DOUBLE price "묶인 행의 평균"
    }

    articles {
        VARCHAR article_id PK "상품 1개 = 1행"
        BIGINT product_code
        VARCHAR prod_name
        VARCHAR product_type_name "유형 (no + name)"
        VARCHAR product_group_name
        VARCHAR colour_group_name "색상 (code + name)"
        VARCHAR department_name "부서 (no + name)"
        VARCHAR garment_group_name "소재 묶음 (no + name)"
        VARCHAR detail_desc "NULL 416"
    }
```

> `articles`는 25개 중 주요 컬럼만 그렸다. PK / FK는 조인 기준을 나타낸 것이고, DB에 제약으로 선언하지는 않았다.

| 테이블 | 행 수 | 컬럼 | 한 행의 의미 | raw와 다른 점 |
|---|---|---|---|---|
| `clean.customers` | 1,371,980 | 7 | 고객 1명 | `FN` / `Active` NULL → 0, club / 뉴스 NULL → `'UNKNOWN'`, 뉴스 `'None'` → `'NONE'`, `postal_code` 최다값 → NULL |
| `clean.transactions` | 28,583,889 (raw 31,788,324) | 6 | 날짜 + 고객 + 상품 + 채널 | 같은 조합을 묶어 `qty` = 개수, `price` = 평균 |
| `clean.articles` | 105,542 | 25 | 상품 1개 | 없음 (`'Unknown'`, `-1`도 그대로) |

`clean.articles`의 나머지 컬럼은 무늬(`graphical_appearance`), 색 밝기(`perceived_colour_value`), 대표 색(`perceived_colour_master`), `index`, `index_group`, `section`의 코드 / 이름 짝과 위 그림에 이름만 그린 컬럼의 코드다.

---

## 5. 쌓는 순서 & 작업 순서

### 쌓는 순서 (무엇이 더 바닥에 깔리는지)

| # | 층 | 이유 |
|---|---|---|
| 1 | **기준**: 시간 분할 + MAP@12 | 모든 단계를 "점수가 올랐나?"로 판단하는 자. 중간에 바뀌면 비교 불가 |
| 2 | **데이터**: clean 테이블 | 자로 잴 대상이 깨끗해야 함 |
| 3 | **베이스라인**: 최근 인기 Top12 | "넘어야 할 선" ← **여기까지 E2E 기본** |
| 4 | 후보 생성 (Recall@100) | 후보에 없는 상품은 랭커가 못 고름 → 후보가 먼저 |
| 5 | 피처 + 랭커 | 그다음 순서 매기기 |
| 6 | 후처리, 실험 | 마지막에 다듬기 |

### 실제 작업 순서 & 진행 상황

clean이 있어야 기준을 만들 수 있어서, 작업은 데이터가 먼저다.

| # | 작업 | 상태 |
|---|---|---|
| 0 | 환경 세팅, DB raw 적재, EDA, DB 설계(목적·개념·논리) | ✅ 완료 |
| 1 | clean 테이블 | 🔄 진행 중 |
| 2 | 시간 분할 + MAP@12 함수 | ⏳ 예정 |
| 3 | 인기 베이스라인 (E2E 기본 완성) | ⏳ 예정 |
| 4 | 후보 생성 (Recall@100) | ⏳ 예정 |
| 5 | 피처 + 랭커 (LightGBM) | ⏳ 예정 |
| 6 | 후처리, 실험 (Ablation, 세그먼트 분석) | ⏳ 예정 |

---

## 6. 📈 제출 기록

**① 베이스라인 (E2E 기본 파이프라인)**

| 단계 | 방법 | 내 검증 MAP@12 | 캐글 Public | 캐글 Private |
|---|---|---|---|---|
| 인기 베이스라인 | 최근 1주 인기 Top12 | 0.00898 | 0.00748 | 0.00738 |
| 후보 생성 | 규칙 기반 후보 (Recall@100) | - | - | - |
| 랭커 | LightGBM 기본 피처 | - | - | - |

**② 실험 · 개선**

| 실험 | 변경 사항 | 가설 | 내 검증 MAP@12 | 캐글 Public | 캐글 Private | 결론 (채택/기각) | 비고 |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

- ①은 칸이 고정이고, 단계가 끝날 때마다 채운다.
- ②는 실험할 때마다 한 줄씩 늘어난다. 실험 전에 변경 사항을 정하고 기록한다 (목표 3번).

---

## 7. 책 활용 (파이썬과 JAX로 추천 시스템 구축하기)

| 장 | 방식 |
|---|---|
| 설계 (4) | 복습하며 설계 |
| DB (6) | 실습 먼저 |
| 검증 (11) | 책 먼저 |
| 후보·랭커 (9, 10, 12), 실험 (14, 15, 17) | 베이스라인 확정 후 책 먼저 |
| Spark, 7, 16장 | 건너뜀 |

---

## 8. 운영 규칙

- **샘플**: 고객 단위 랜덤 10%, 시드 고정 (1~3주차), 랭커부터 전체 데이터
- **배포**: 선택, 4주차 랭커 하면서 결정 (웹·HTML 추천기)
- **검증 기간**: 검증 설계 단계에서 결정
- **실험 기록**: 모든 실험·평가 결과는 DuckDB `experiments` 테이블에 저장, 회고는 `docs/experiments.md`, 핵심 결과만 README 제출 기록에 요약

---

## 9. 기술 스택

| 영역 | 사용 |
|---|---|
| 언어 | Python 3.13 |
| DB | DuckDB |
| 데이터 처리 | pandas, pyarrow, numpy |
| 모델 | scikit-learn, LightGBM (예정) |
| 실험/분석 | Jupyter, matplotlib |

---

## 10. 폴더 구조

```text
recsys-db-project/
├── data/                 # raw CSV files (gitignored)
├── db/                   # hm.duckdb database file (gitignored)
├── docs/
│   ├── daily/            # daily retrospectives (Day01.md ...)
│   ├── decisions.md      # design & data decisions
│   └── experiments.md    # experiment retrospectives
├── notebooks/            # working notebooks (EDA, experiments)
├── sql/                  # SQL per data layer (mirrors DB schemas)
│   ├── 01_raw/           # CSV → raw (load_raw.sql)
│   ├── 02_clean/         # raw → clean
│   └── 03_features/      # clean → features
├── src/
│   ├── db.py             # DB connection (empty for now)
│   ├── collector/        # candidate generation → candidates
│   ├── ranker/           # features + LightGBM → scores
│   ├── server/           # top-12 selection, filtering, bias/diversity → recommendations
│   └── evaluation/       # evaluation (MAP@12, etc.)
├── eda.ipynb             # initial EDA
├── main.py               # entry point to run the full E2E pipeline (later)
├── requirements.txt
└── README.md
```

> `data/`, `db/` 내용물과 `*.duckdb`는 `.gitignore`로 제외됨

### 역할 분담

| 무엇 | 어디서 |
|---|---|
| 데이터 변환 (raw → clean → features) | `sql/` 파일, DuckDB가 실행 |
| DB 열고 SQL 실행 | Python (`notebooks/`, 나중에 `main.py`) |
| 후보 생성, 랭커, 평가 | Python, `src/` 아래 |

---

## 11. 진행 기록

| 문서 | 담는 것 |
|---|---|
| [`docs/daily/`](docs/daily/) | 간단한 하루 기록 — [Day01](docs/daily/Day01.md) |
| [`docs/experiments.md`](docs/experiments.md) | 실험 결과와 판단 |
| [`docs/decisions.md`](docs/decisions.md) | 설계·데이터 결정과 그 이유 (DB, EDA, 전처리, 피처 기준), 날짜순 |
