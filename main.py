"""인기 베이스라인을 처음부터 끝까지 실행한다.

VS Code 실행 버튼을 누르면 fold3을 채점한다.

채점:      python main.py
다른 기간: python main.py --period fold1
제출 파일: python main.py --submit popularity_1w
           (submission/popularity_1w.csv로 저장)

점수를 experiments 표에 저장 (sql/experiments.sql 빈칸을 채운 다음부터 가능)
채점 + 저장: python main.py --save 01_baseline_popularity --note "최근 7일 구매 고객 수 top12"
캐글 점수:   python main.py --kaggle 01_baseline_popularity --public 0.00748 --private 0.00738 --note "..."
"""
import argparse
import sys
from pathlib import Path

# 이 프로젝트 폴더에서 src를 찾게 한다. 이 파일을 실행하는 동안만 적용되고 PC 설정은 안 바뀐다.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.collector.popularity import collect_popular
from src.db import connect
from src.evaluation.experiments import load_create_sql, make_row, save_rows
from src.evaluation.ground_truth import load_ground_truth
from src.evaluation.metrics import evaluate
from src.evaluation.periods import PERIODS, SUBMISSION_START, get_target_week
from src.ranker.popularity_ranker import rank_by_buyers
from src.server.recommend import recommend_same_items
from src.server.submission import (
    build_submission,
    get_submission_path,
    load_all_customers,
    save_submission,
)


def run_evaluation(con, period):
    target_start, _ = get_target_week(period)
    ranked = rank_by_buyers(collect_popular(con, target_start))
    truth = load_ground_truth(con, period)
    recommendations = recommend_same_items(truth["customer_id"].unique(), ranked)
    scores = evaluate(recommendations, truth)

    print(f"[{period}] 목표 주 시작일 {target_start}, 채점 고객 {len(recommendations):,}명")
    print("추천 12개:", " ".join(ranked))
    for name, score in scores.items():
        print(f"{name:<13}{score:.5f}")
    return scores.to_dict(), len(recommendations)


def run_submission(con, name):
    path = get_submission_path(name)
    ranked = rank_by_buyers(collect_popular(con, SUBMISSION_START))
    recommendations = recommend_same_items(load_all_customers(con), ranked)
    save_submission(build_submission(recommendations), path)
    print(f"검증 통과, 저장 완료: {path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--period", choices=PERIODS, default="fold3")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--submit", metavar="이름", help="채점 대신 이 이름으로 제출 파일 만들기")
    action.add_argument("--save", metavar="실험이름", help="채점한 점수를 experiments 표에 저장")
    action.add_argument("--kaggle", metavar="실험이름", help="캐글 점수를 experiments 표에 저장")
    parser.add_argument("--note", help="무엇을 바꿨는지 (저장할 때 필요)")
    parser.add_argument("--public", type=float, help="캐글 Public 점수")
    parser.add_argument("--private", type=float, help="캐글 Private 점수")
    args = parser.parse_args()

    if args.save or args.kaggle:
        if not args.note:
            parser.error("저장하려면 --note로 무엇을 바꿨는지 적어주세요")
        load_create_sql()  # 빈칸이 남아 있으면 채점하기 전에 멈춘다

    if args.kaggle:
        kaggle_scores = {"kaggle_public": args.public, "kaggle_private": args.private}
        rows = [make_row(args.kaggle, period, args.note, {"MAP@12": score})
                for period, score in kaggle_scores.items() if score is not None]
        if not rows:
            parser.error("--public이나 --private 점수를 적어주세요")
        save_rows(rows)
        return

    with connect() as con:
        if args.submit:
            run_submission(con, args.submit)
            return
        scores, n_customers = run_evaluation(con, args.period)

    if args.save:
        save_rows([make_row(args.save, args.period, args.note, scores, n_customers)])


if __name__ == "__main__":
    main()
