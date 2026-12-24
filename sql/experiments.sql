-- 실험 점수를 저장하는 표. 실험 하나를 기간 하나에서 채점할 때마다 한 줄이 생긴다.
-- 이 파일은 점수를 저장할 때마다 실행된다.
-- 표가 이미 있으면 그대로 둔다. 저장된 기록은 지워지지 않는다.
-- 기본키(experiment + period)가 같은 줄은 하나만 있을 수 있다.
CREATE TABLE IF NOT EXISTS experiments (
  experiment   VARCHAR,    -- 실험 이름  예) 01_baseline_popularity
  period       VARCHAR,    -- 기간       예) fold3, kaggle_public
  change_note  VARCHAR,    -- 무엇을 바꿨나
  map          DOUBLE,     -- 0.00898 같은 점수
  ndcg         DOUBLE,
  precision    DOUBLE,
  recall       DOUBLE,
  hit_rate     DOUBLE,
  n_customers  INTEGER,    -- 채점한 고객 수
  run_at       TIMESTAMP,  -- 저장한 시각
  PRIMARY KEY (experiment, period)
);
