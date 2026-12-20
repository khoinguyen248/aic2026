"""Single-moment retrieval evaluation (Chapter 7): Recall@K and MRR per model.

Run inside the backend container (needs the encoders and Qdrant):

    docker compose exec backend-api python -m app.eval.eval_single \
        --queries app/eval/queries_single.json --models beit3,jina,pe --k 1,5,10,100 \
        --tol-frames 25 --out app/eval/out

Query file (see queries_single.template.json):
    [{"id": "s01", "query": "...", "department": "news", "evidence": "visual",
      "gt": {"video_id": "L21_V001", "frame_ids": [1234]}}]
A result is relevant when it comes from the ground-truth video and lies within
``tol-frames`` of one of the ground-truth frames.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import statistics
import time


def is_hit(result: dict, gt: dict, tol: int) -> bool:
    if result.get("video_id") != gt["video_id"]:
        return False
    try:
        fid = int(result.get("frame_id"))
    except (TypeError, ValueError):
        return False
    return any(abs(fid - int(g)) <= tol for g in gt["frame_ids"])


def first_hit_rank(results: list[dict], gt: dict, tol: int) -> int | None:
    for rank, res in enumerate(results, start=1):
        if is_hit(res, gt, tol):
            return rank
    return None


def summarize(ranks: list[int | None], ks: list[int]) -> dict:
    n = len(ranks) or 1
    row = {f"R@{k}": sum(1 for r in ranks if r is not None and r <= k) / n for k in ks}
    row["MRR"] = sum(1.0 / r for r in ranks if r is not None) / n
    return row


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--queries", required=True)
    parser.add_argument("--models", default="beit3,jina,pe")
    parser.add_argument("--k", default="1,5,10,100")
    parser.add_argument("--tol-frames", type=int, default=25)
    parser.add_argument("--out", default="app/eval/out")
    args = parser.parse_args()

    from search_engine import SearchEngine

    ks = [int(k) for k in args.k.split(",")]
    queries = json.load(open(args.queries, encoding="utf-8"))
    engine = SearchEngine()
    os.makedirs(args.out, exist_ok=True)

    rows, per_query = [], []
    for model in args.models.split(","):
        ranks, latencies = [], []
        for q in queries:
            started = time.perf_counter()
            results = engine.text_search(q["query"], model=model, top_k=max(ks))
            latencies.append(time.perf_counter() - started)
            rank = first_hit_rank(results, q["gt"], args.tol_frames)
            ranks.append(rank)
            per_query.append({"model": model, "id": q["id"],
                              "evidence": q.get("evidence", ""), "rank": rank})
        row = {"model": model, "queries": len(queries), **summarize(ranks, ks),
               "latency_p50_s": statistics.median(latencies) if latencies else 0.0}
        rows.append(row)
        print(row)

    with open(os.path.join(args.out, "single_results.csv"), "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    with open(os.path.join(args.out, "single_per_query.json"), "w", encoding="utf-8") as fh:
        json.dump(per_query, fh, indent=2, ensure_ascii=False)
    print(f"written to {args.out}")


if __name__ == "__main__":
    main()
