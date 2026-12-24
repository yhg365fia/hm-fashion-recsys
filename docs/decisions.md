# Decisions

## 2026-12-22 clean 층
- articles 남은 결측: 판매 비중이 작아(0.03~1.23%) 원본 값 유지
- articles 컬럼: 25개 전부 유지, 코드/이름 짝은 features에서 고르기
- transactions: 날짜+고객+상품+채널로 묶고 qty=개수, price=평균
- clean 3개 모두 TABLE (raw가 고정이라 자동 반영이 필요 없음)
- postal_code 최다값(120,303명)은 미입력으로 추정해 NULL 처리

### clean 테이블 구조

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

## 2026-12-23 EDA와 검증 설계

### 결정
| 항목 | 결정 | 근거 |
|---|---|---|
| 예측 목표 | 2020-09-23 ~ 09-29 (7일), 고객당 12개 | 데이터 마지막 날(09-22) 바로 다음 주 |
| 검증 (2020) | fold1 = 9/2~9/8, fold2 = 9/9~9/15, fold3 = 9/16~9/22 | 목표 주와 가장 가까운 3주 |
| 학습 기록 | 각 fold 시작 전날까지만 사용 | 미래 정보가 섞이는 것을 막기 위해 |
| 백테스트 (2019) | 9/23~9/29와 그 직전 2주 | 작년 같은 시기에도 통하는지 확인 |
| 인기 베이스라인 | 목표 주 직전 7일 동안 산 고객 수가 많은 상품 12개 | 인기 상품이 빠르게 바뀜 (1번) |
| 이미 산 상품 | 제외하지 않음 | 다시 사는 경우가 있음 (2번) |
| 재구매 후보 | 최근 4주 구매 상품 | 1주 1.5% → 4주 2.3%, 12주로 늘려도 2.8% (2번) |

### 1. 인기 상품은 빨리 바뀐다
주간 top 12가 이전 주의 top 12와 겹치는 개수 (최근 12주 평균)

| 1주 전 | 2주 전 | 4주 전 | 8주 전 |
|---|---|---|---|
| 3.7개 | 1.8개 | 0.8개 | 0.6개 |

### 2. 재구매는 적지만 있다
마지막 주의 고객-상품 쌍 중 이전에 이미 산 비율

| 1주 이내 | 4주 이내 | 12주 이내 | 104주 이내 |
|---|---|---|---|
| 1.5% | 2.3% | 2.8% | 3.9% |

### 3. 주간 판매량
![주간 판매량](image/01_weekly_sales.png)
- 두 해의 모양이 비슷하다. 6월 말, 11월 말, 12월 중하순에 튀고, 2019-10-01쯤에도 약 42만으로 튄다.
- 마지막 몇 주는 약 24만~28만으로 잔잔하다.
- 튀는 이유(할인 행사 등)는 추측이고 확인하지 않았다.

### 4. 요일별 하루 평균 판매량
![요일별 하루 평균 판매량](image/02_weekday_avg_sales.png)
- 토요일(48,090)이 가장 많고 일요일(38,415)이 가장 적다.
- 7일 전체를 예측하므로 요일 차이의 영향은 작을 것으로 본다.

### 5. 상품군
![상품군별 판매 비중](image/03_product_group_share.png)
- 상의 39.49%, 하의 22.17%, 전신 11.18%로 세 상품군이 약 73%다.

![상품 1개당 평균 판매량](image/04_sales_per_article.png)
- 상품 1개당으로 보면 수영복(825)이 1위, 속옷(467)이 2위다. 상의는 294다.

![월별 상품군 비중](image/05_monthly_product_group_share.png)
- 수영복은 5~6월 약 15%에서 9월 약 2%로 줄고, 상의는 9월에 약 48%까지 오른다 (그래프에서 읽은 값).
- 두 해가 같은 모양이다. 목표 주는 계절이 바뀌는 때라 오래된 인기는 맞지 않을 수 있다.

### 6. qty
![qty별 행 수](image/06_qty_rows.png)
- 1개가 25,872,537행(90.5%)이고, 51개 이상은 45행뿐이다. 세로축은 로그 스케일이다.
- qty는 한 고객이 같은 날 같은 채널에서 같은 상품을 산 개수다. 고객의 총 구매 수가 아니다.

### 7. 고객별 구매 수 (2년)
![고객별 구매 수 분포](image/09_purchases_per_customer.png)
- 오른쪽으로 긴 롱테일이다. 중앙값 9개, 평균 23.2개, 가장 흔한 값은 1개(9.6%)다.
- 101개 이상 산 고객은 4.1%, 구매가 없는 고객은 0.7%다. 그래프는 100개까지만 그렸다.

### 8. 구독과 구매 수
![구독 관련 비율](image/07_subscription_share.png)
- FN = 1은 34.8%, Active = 1은 33.8%, 클럽 ACTIVE는 92.7%, 뉴스 Regularly는 34.8%다.
- FN과 뉴스 수신은 99.7% 일치해서 거의 같은 정보다.

![구독별 고객당 구매 수](image/08_purchases_by_subscription.png)

| | 평균 | 중앙값 |
|---|---|---|
| FN 1 / 0 | 28.5 / 20.3 | 13 / 8 |
| Active 1 / 0 | 28.8 / 20.3 | 13 / 8 |

- 구독 고객이 더 많이 산다. 관련이 있다는 뜻이고, 구독이 원인이라는 뜻은 아니다.
- Active의 정확한 의미는 공식 설명이 없어 추정이다.

### 9. 채널
![채널별 판매 비중](image/10_channel_share.png)
- 온라인 70.4%, 매장 29.6%다.
- 2020년 4월은 매장 판매가 없다. 코로나 휴점으로 추정한다. 9월에는 약 31%로 돌아왔다.
- 1 = 매장, 2 = 온라인은 널리 쓰이는 해석이고 Kaggle 공식 설명은 아니다.

### 나중에 실험할 것
- 후보 단계: 채널마다 인기 상품이 다른지 확인
- 랭커 단계: 작년 같은 주의 상품군 비중 변화, 뉴스 구독 × 신상품을 feature로 추가
- 평가: 많이 사는 고객과 적게 사는 고객의 점수를 나눠서 보기

### 제안 (아직 확정 아님)
- FN과 뉴스 수신은 하나만 쓰기
- 최근 2주 인기도 한 번 채점해서 1주와 비교하기

## 2026-12-23 베이스라인 설계와 구조

### 결정
| 항목 | 결정 | 근거 |
|---|---|---|
| 인기 기준 | 산 고객 수 (`SUM(qty)` 아님) | 한 명이 많이 사도 1명으로 세서 대량 구매의 영향을 줄임 |
| 추천 방식 | 상위 12개를 모든 고객에게 똑같이 | 개인화가 없는 기준 점수. 이후 단계의 이득을 여기에 비교 |
| 실행 파일 | 루트의 `main.py`, `src/`는 부품만 | 실행하는 곳을 하나로 모음 |
| 제출 파일 | 항상 `submission/`에 실험마다 다른 이름으로 저장, git에는 안 올림 | 실험별로 구분하고, 파일이 큼 |
| 점수 기록 | DB의 `experiments` 표에 저장 (12/24 구현 완료) | 실험끼리 비교하기 쉽게 |

### 부품별 역할
| 부품 | 베이스라인에서 하는 일 |
|---|---|
| Collector | 직전 7일의 인기 상품 12개 고르기 |
| Ranker | 산 고객 수가 많은 순으로 정렬 |
| Server | 모든 고객에게 붙이기, 제출 파일 만들기와 검증 |
| Evaluation | 기간별 정답지로 MAP / NDCG / Precision / Recall / HitRate @12 채점 |

### experiments 표 설계
- 한 줄 = 실험 하나 × 기간 하나. 같은 실험을 같은 기간으로 다시 돌리면 덮어쓴다.
- 컬럼: `experiment`, `period`, `change_note`, `map`, `ndcg`, `precision`, `recall`, `hit_rate`, `n_customers`, `run_at`
- 캐글 점수는 `period`를 `kaggle_public` / `kaggle_private`로 넣고, MAP 외의 지표는 비운다. (12/24부터 Public만 저장)
- 이렇게 하면 fold 평균을 구하기 쉽고, 백테스트를 추가해도 표를 고치지 않아도 된다.

### 미정
- 채점 대상: 그 주에 구매한 고객만 채점할지 (지금 코드는 이 방식)
- 채택 기준: 빠른 실험은 fold3으로 보고, 새 방법은 fold 1~3 평균 MAP@12가 오를 때 채택할지 (베이스라인 평균 0.00756)

## 2026-12-24 점수 저장

### 결정
| 항목 | 결정 | 근거 |
|---|---|---|
| 기본키 | `(experiment, period)` 복합 기본키 | 실험 이름이나 기간 하나만으로는 한 줄이 정해지지 않음 |
| 같은 실험을 다시 저장할 때 | `INSERT OR REPLACE`로 덮어쓰기 | 같은 점수가 두 줄로 쌓여 평균이 틀어지는 것을 막음 |
| 캐글 점수 | 앞으로 Public만 저장 (`kaggle_public`) | 이미 저장한 베이스라인의 Private 점수(0.00738)는 그대로 둠 |

- 실제 DB에서 fold3을 다시 저장해 확인했다. 줄은 5개 그대로이고 fold3만 새로 바뀌었다.
- fold 평균을 구할 때는 캐글 줄이 섞이지 않게 `WHERE period LIKE 'fold%'`를 붙인다.
- 12/23의 미정 2개(채점 대상, 채택 기준)는 아직 미정이다.
