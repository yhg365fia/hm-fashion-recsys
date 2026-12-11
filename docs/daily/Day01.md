# Day01

## 오늘 한 일
- Kaggle H&M Personalized Fashion Recommendations 데이터를 DuckDB(`db/hm.duckdb`)에 적재
  - 적재 전에 `LIMIT`, `DESCRIBE`, `SUMMARIZE`로 CSV 3개의 구조·타입·결측 먼저 확인
  - `article_id`는 VARCHAR로 지정해서 raw 테이블 3개 생성 (transactions 31,788,324 / articles 105,542 / customers 1,371,980)
- `eda.ipynb` 만들어서 EDA 환경 세팅
- 프로젝트 전체 흐름과 평가 지표 확정
- DB 설계 1~3단계 진행 (용도 → 개념 → 논리)
  - 테이블 관계, PK, 식별/비식별 관계 정리

## 판단 / 배운 점
**데이터 이해**
- transactions는 한 행이 **고객 × 상품 × 날짜의 구매 1건**이고, 같은 내용의 중복 행도 있다
- 결측: transactions 0%, customers는 FN·Active가 약 65% 비어 있음
- articles는 NULL이 아니라 `-1`, `Unknown` 형태의 **숨은 결측**이 있다
- 거래가 한 번도 없는 고객·상품이 있음 → 콜드 스타트 대응 필요
- articles 25열 중 id↔name 중복, 색상 3단 계층 → 나중에 컬럼 정리 필요
- `product_code`(디자인) 1 : `article_id`(색상) N 구조 → 후보 생성 때 힌트가 될 수 있음

**DB / SQL**
- `article_id`는 숫자로 읽으면 앞자리 0이 날아가서 JOIN 키가 안 맞는다 → VARCHAR
- raw는 수정 없이 그대로 두고, 전처리는 clean 레이어에서 한다 (재현성)
- PK: `customer_id`, `article_id`는 자연키, transactions는 중복 행 때문에 대리키 `txn_id`
- 고객·상품 ↔ 거래는 1:N, 거래 PK에 부모 키를 넣지 않는 **비식별 관계**

**설계 / 평가**
- 지표: MAP@12 최종, NDCG@12 보조, Precision·Recall·HitRate는 원인 분석용
- 기본 파이프라인을 끝까지 한 번 먼저 만들고, 그다음 단계별로 개선한다 → 모든 개선을 같은 기준으로 비교할 수 있음

**막혔던 것**
- `.show()`에서 열이 잘림 → `max_width`, `max_col_width` 지정
- `hm.duckdb` 파일 손상 에러 → 에디터로 열었던 파일 삭제 후 재생성
- 노트북 출력 누락 → 결과를 변수에 담아 셀 마지막 줄에 출력

**느낀 점**
- 타입, 키, 관계, MAP 같은 기초 개념이 흐려져 있어서 여러 번 다시 물어봤고, 그때마다 진행이 멈췄다.
- 대신 바로 적재하지 않고 다른 CSV까지 먼저 확인하고, raw 데이터는 건드리지 않기로 하는 등 진행 순서와 설계 결정은 직접 정하면서 갔다.
- 다음부터는 설계 단계마다 개념을 짧게 정리하고 넘어가야겠다.
- 한 줄 정리: **DB 설계는 테이블을 만드는 게 아니라, 나중에 어떤 질문을 던질지 먼저 정하는 것**

## 다음
1. DB 설계 4단계
   - 레이어 나누기 (raw → clean → feature)
2. DB 설계 5단계
   - 물리 설계: 타입, 뷰 vs 테이블
3. clean 테이블 생성
   - PK 유일성 검증

---

## 내가 쓰는 회고
### 오늘 한 일
- 

### 배운 점
- 
