# Day06

## 오늘 한 일
- articles 남은 결측의 판매 비중을 쿼리 1번으로 확인
  - `graphical_appearance` Unknown 0.03%, `garment_group` Unknown 1.23%, `perceived_colour_value` 'Undefined' 0.07%, `detail_desc` NULL 0.36%
  - 결정: 비중이 작아서 원본 값 그대로 유지한다
  - `perceived_colour_master` Unknown 685개는 목록에서 빠져 있었다. 지금 표에는 원본 그대로 들어 있다
- articles 컬럼 고르기
  - 이름 컬럼은 빼는 게 맞지 않나 고민했다
  - 결정: clean에는 사람이 확인하는 용도로 25개 전부 남기고, 모델 입력용은 features에서 고른다. 코드 / 이름 1:1 확인도 그때 한다
- 남은 clean 설계 결정
  - transactions `GROUP BY`에 `sales_channel_id`를 포함한다
  - clean 3개는 모두 VIEW가 아니라 TABLE로 만든다
- `sql/02_clean/`에 `customers.sql`, `articles.sql`, `transactions.sql` 작성, 노트북에서 실행
  - SQL 초안은 Claude에게 받고, 내용을 이해하면서 실행했다
- 결과 검증
  - customers: 1,371,980행 = raw, `FN` / `club_member_status` 결측 0, `postal_code` 결측 120,303
  - articles: 105,542행 = raw = 고유 `article_id` 수
  - transactions: raw 31,788,324행 → clean 28,583,889행. `SUM(qty)` = raw 행 수, 3,204,435줄(10.1%)이 묶였다. 최대 `qty`는 570
- 오류 해결: `../sql/02_clean/customers.sql`에서 `FileNotFoundError`
  - 노트북 기준 위치가 프로젝트 루트라서 `../` 없이 `sql/02_clean/customers.sql`로 써야 했다

## 판단 / 배운 점
**데이터 이해**
- `_no`가 붙은 컬럼은 번호일 뿐이고 크기에는 의미가 없다
- 같은 날 / 고객 / 상품 / 채널로 묶으면 거래의 10.1%가 줄어든다. 줄어든 만큼은 `qty`에 남아 있다

**DB / SQL**
- 0 / 1의 평균은 비율이다. `100 * AVG((조건)::INT)`로 조건에 맞는 비율(%)을 바로 구한다
- `COALESCE`는 NULL을 다른 값으로 채우고, `CASE WHEN`은 조건에 따라 값을 바꾼다
- `LIKE 'x%'`는 x로 시작하는 값을 찾는다
- `CREATE OR REPLACE TABLE ... AS`는 쿼리 결과로 표를 만들고, 이미 있으면 새로 바꾼다
- VIEW는 쿼리만 저장하고, TABLE은 결과를 저장한다

**설계 / 전처리**
- clean은 거의 다 남기고, 고르는 일은 features에서 한다
- raw가 고정이라 자동 반영이 필요 없어서 clean은 TABLE로 충분하다
- 묶은 뒤에는 `SUM(qty)`가 raw 행 수와 같은지 보면 빠진 거래가 없는지 확인할 수 있다

**Git**
- SQL 파일은 git에 올리고, 데이터 / DB 파일은 올리지 않는다
- `.gitkeep`은 빈 폴더 유지용, `.gitignore`는 제외용이다
- 한 줄 정리: **clean은 거의 다 남기고, 고르는 건 features에서 한다**

## 다음
1. git 커밋 / 푸시
   - `sql/02_clean/` SQL 3개와 문서
2. EDA 시작
3. 대량 구매 확인
   - 최대 `qty` 570 같은 구매가 얼마나 있는지 EDA에서 본다

---

## 내가 쓰는 회고 (오늘 한 일 / 배운 점)
- 
