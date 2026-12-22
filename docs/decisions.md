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
