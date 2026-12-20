# Day04

## 오늘 한 일
- clean 층 결정 시작 (코드는 아직 안 씀)
- transactions 중복 처리 결정
  - 중복 행은 버리지 않고 `GROUP BY t_dat, customer_id, article_id` (+ `sales_channel_id` 제안)로 접는다
  - `qty = COUNT(*)`로 수량 신호를 남기고, `price`는 `AVG`
  - `raw`는 그대로 두고 `clean.transactions`로 만든다 (`sql/02_clean/`)
- customers 결측 확인 (읽기 전용 조회)
  - `FN` 65%, `Active` 66% NULL이고 값은 1 / NULL뿐 (0 없음) → NULL = 0
  - `club_member_status`: ACTIVE 93%, PRE-CREATE, LEFT CLUB / NULL → `'UNKNOWN'`
  - `fashion_news_frequency`: `'None'`(2건) → `'NONE'`, NULL → `'UNKNOWN'`
  - `age`: 숫자 그대로, NULL도 그대로
  - `customer_id` 중복 0 → PK 가능
  - `postal_code`: 해시값 하나에 120,303명 (8.8%, 2위는 261명) → '주소 없음'으로 추정해 NULL 처리 (가정)
  - `FN` x `fashion_news_frequency` 교차표 99.7% 일치, `Active` = 1은 전부 `FN` = 1
- articles 숨은 결측 파악
  - `detail_desc` NULL 416
  - `-1` / Unknown: `product_type` 121, `product_group` 121, `graphical_appearance` 52, `colour_group` 28, `perceived_colour_value` 28
  - `perceived_colour_value` 'Undefined'(6) 105, `perceived_colour_master` 685
  - `garment_group` Unknown(코드 1001) 3,873
  - 처리 방법(그대로 / NULL / `'UNKNOWN'`)은 아직 안 정했다

## 판단 / 배운 점
**데이터 이해**
- 중복 행은 지우면 정보가 사라진다. `DISTINCT`는 그냥 하나로 합치고, `GROUP BY` + `COUNT`는 합치면서 몇 번이었는지 남긴다
- `age`를 0이나 중앙값으로 채우면 가짜 나이가 생긴다. 나이대 구간이나 결측 예측은 features / 실험 단계에서 한다
- 해시값은 원래 값을 알아볼 수 없게 바꾼 값이다. 한 값에 8.8%가 몰렸으면 진짜 주소보다 '빈 값'일 가능성이 크다
- 이름이나 개수가 비슷한 컬럼은 교차표로 같은 정보인지 확인한다. `FN`과 news는 사실상 같은 정보이고, 0.3% 불일치는 노이즈로 보고 넘어간다
- articles에서 개수가 같은 컬럼끼리(121, 28)는 같은 행일 거라는 가설이다. 교차표로 확인할 예정
- `garment_group`은 `product_type`과 기준이 달라서 애매한 상품이 Unknown으로 빠진다
- Kaggle엔 컬럼 공식 설명이 없다 → 해석은 가정으로 `decisions.md`에 남긴다

**설계 / 전처리**
- 예전 Kaggle 전처리는 결측·중복·이상치 + 인코딩·시계열 변환을 한 번에 했다
- DB에서는 clean(중복·결측·키)과 features(인코딩, 나이대 등)를 층으로 나눈다 → 재사용이 쉽다
- 이진 플래그는 0/1 자체가 범주형 표현이라 LightGBM은 그대로 쓴다. 값이 여러 개인 범주형은 모델 단계에서 `category`로 지정한다
- LightGBM은 숫자 NULL을 분기에서 스스로 처리한다

**느낀 점**
- 결정이 계속 이어져서 에너지가 많이 들었다.
- 처음 customers에서는 안목을 도움받으면서 혼자 판단하려고 했고, articles에서는 내가 먼저 판단하고 Claude가 조정하는 방식으로 했다.
- 한 줄 정리: **clean은 지우지 않고 정리만, 해석은 가정으로 남긴다**

## 다음
1. articles 교차표 확인 후 결측 처리 결정
   - 개수가 같은 컬럼끼리 같은 행인지
2. articles 컬럼 고르기
   - 코드 / 이름 짝 중 무엇을 남길지
3. VIEW vs TABLE 결정
4. `docs/decisions.md`에 오늘 결정 기록
5. `sql/02_clean/` SQL 작성

---

## 내가 쓰는 회고 (오늘 한 일 / 배운 점)
-
