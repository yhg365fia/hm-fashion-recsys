# Day05

## 오늘 한 일
- 실험 기록 도구 비교: W&B vs MLflow
  - MLflow autolog는 LightGBM 파라미터 / 학습 지표만 자동으로 남긴다. MAP@12처럼 직접 만든 지표는 수동 기록
  - 결정: 도구 없이 DuckDB `experiments` 테이블 하나로 기록한다 (DB 프로젝트 취지, 기록처 하나)
  - 랭커 단계에서 관리가 어려워지면 MLflow 재검토
- articles 결측 교차표 확인
  - `product_type_no = -1` ↔ `product_group_name = 'Unknown'` 121행이 정확히 같은 행
  - `colour_group_code = -1` ↔ `perceived_colour_value_name = 'Unknown'` 28행도 정확히 같은 행
  - 엇갈린 행 0 → Day04 가설 확인
- 결측 121개 상품 판매 확인
  - 113개 판매, 8개 미판매, 총 97,040건 (전체 3,178만 건의 약 0.3%)
  - 상품당 평균 802 vs 일반 301, 중앙값 300 vs 63 → 개별로는 인기 상품
  - 상위 5개는 란제리 / 스포츠 하의, `department` / `section` / `garment_group`은 다 있다
- 최빈값 대체 시도
  - `department` + `section` + `garment_group` 그룹별 최빈 type (`mode`, `arg_max`)과 `top_share` 계산
  - `top_share` 0.2~0.3에서 오답 (Baby Rib Dress → T-shirt, loose tee → Bra, trousers → T-shirt)
  - 1.0은 맞았다 (단, 그룹 크기가 작으면 우연일 수 있다)
- 결정: type / group 결측 121행은 `-1` / `'Unknown'`을 하나의 범주로 유지 (색상 28행도 동일). 피처 단계에서 필요하면 재검토

## 판단 / 배운 점
**데이터 이해**
- `product_type`은 무슨 물건인지, `department`는 스타일 라인 / 담당, `section`은 큰 코너, `garment_group`은 소재·형태 묶음이다
- 결측 상품이 전체 비중은 작아도 개별로는 인기 상품일 수 있다. 개수와 판매 비중을 같이 봐야 한다
- 판매량은 치우쳐 있어서 평균보다 중앙값이 실제 모습을 더 잘 보여준다

**DB / SQL**
- 비교식을 `SELECT`에 넣으면 true / false로 묶이는 교차표가 된다. `WHERE`는 행을 거르고, `SELECT` 비교식은 이름표를 붙인다
- `LEFT JOIN`은 안 팔린 상품도 남기고, `JOIN`은 양쪽에 있는 것만 남긴다
- `COUNT(t.col)`은 NULL을 빼고 세고, `COUNT(*)`는 행을 다 센다. `COUNT`는 개수, `SUM`은 양
- `WITH`(CTE)는 임시 표에 이름을 붙이는 것이고 실무에서 많이 쓴다. 별명(alias)으로 표 / 컬럼 이름을 줄인다
- 실행 순서: `FROM` → `JOIN` → `WHERE` → `GROUP BY` → `SELECT` → `ORDER BY` / `LIMIT`
- `<>`는 같지 않음. `GROUP BY` 결과는 그룹당 한 줄이고, 합계 행이 필요하면 `ROLLUP`

**설계 / 전처리**
- 영향력(개수 + 판매 비중)을 먼저 보고 처리 깊이를 정한다
- 1% 미만이고 다른 컬럼으로 대체 가능하면 Unknown으로 유지하고 넘어간다
- 최빈값 대체는 `top_share`가 낮으면 틀린 값을 만든다. 틀린 값보다 Unknown이 낫다

**느낀 점**
- 에너지는 많이 들었는데 눈에 보이는 결과물이 없어서 허무했다.
- 시간 대부분이 SQL 이해에 들어갔고, 결측 하나를 너무 깊게 팠다.
- clean 단계 계획 3일을 이미 넘겼다.
- 한 줄 정리: **영향력부터 보고, 작으면 Unknown으로 두고 넘어간다**

## 다음
1. 남은 articles 결측 빠르게 처리 (영향력 규칙 적용)
   - `graphical_appearance` 52, `garment_group` Unknown(1001), `perceived_colour_value` 'Undefined' 105, `detail_desc` NULL 0.39%
2. articles 컬럼 고르기
   - 코드 / 이름 짝 중 무엇을 남길지, `DISTINCT` 짝 세기로 1:1 확인
3. transactions `GROUP BY`에 `sales_channel_id` 포함 여부 확정
4. VIEW vs TABLE 결정
5. `docs/decisions.md`에 오늘 결정 기록
6. `sql/02_clean/` SQL 작성 (목표: 다음 작업일)

---

## 내가 쓰는 회고 (오늘 한 일 / 배운 점)
- 
