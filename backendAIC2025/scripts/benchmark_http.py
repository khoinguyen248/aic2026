"""System-level checks on the deployed stack (Chapter 7): latency and access control.

Runs against the gateway, signs in with the demo accounts created by seed_access.py,
and writes Markdown tables.

    python backendAIC2025/scripts/benchmark_http.py --base http://localhost:8088 \
        --accounts backendAIC2025/scripts/demo_accounts.local.json --repeat 30 --out bench_out

Latency is measured end to end through the gateway (including JSON encoding), with
one warm-up call per operation; p50/p95 are reported in seconds.
"""
from __future__ import annotations

import argparse
import json
import statistics
import time
from pathlib import Path

import requests

OPERATIONS = [
    ("Semantic search (BEiT-3)", "POST", "/api/search/collection", {"query": "a news anchor in the studio", "model": "beit3", "top_k": 100}),
    ("Semantic search (Jina)", "POST", "/api/search/collection", {"query": "người dẫn chương trình trong trường quay", "model": "jina", "top_k": 100}),
    ("OCR search", "POST", "/api/search/ocr", {"query": "thời tiết", "k": 100}),
    ("ASR search", "POST", "/api/search/asr", {"query": "chào mừng quý vị", "k": 100}),
    ("Ordered events (3 events)", "POST", "/api/search/trake", {"events": ["a news anchor in the studio", "a map on screen", "a reporter on the street"], "model": "jina", "language": False}),
]


def percentile(values, p):
    values = sorted(values)
    if not values:
        return float("nan")
    k = (len(values) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (k - lo)


def session_for(base, username, password):
    s = requests.Session()
    r = s.post(f"{base}/api/auth/login", json={"username": username, "password": password}, timeout=30)
    r.raise_for_status()
    return s


def latency(base, s, repeat):
    rows = []
    for name, method, path, body in OPERATIONS:
        times, failures = [], 0
        s.request(method, base + path, json=body, timeout=300)  # warm-up
        for _ in range(repeat):
            t0 = time.perf_counter()
            try:
                r = s.request(method, base + path, json=body, timeout=300)
                ok = r.status_code == 200
            except requests.RequestException:
                ok = False
            times.append(time.perf_counter() - t0)
            failures += 0 if ok else 1
        rows.append((name, statistics.median(times), percentile(times, 0.95), failures / repeat))
    return rows


def access_matrix(base, sessions, samples):
    """samples: {"own": (keyframe path, video_id), "other": (...)} for news.editor."""
    news, admin, manager = sessions["news.editor"], sessions["admin"], sessions["archive.manager"]
    anon = requests.Session()
    own_path, own_vid = samples["own"]
    other_path, other_vid = samples["other"]
    cases = [
        ("News user searches (results only from News)", "check",
         lambda: all(r["video_id"].split("_")[0] in samples["news_collections"]
                     for r in news.post(f"{base}/api/search/collection", json={"query": "a person", "top_k": 200}).json()["results"])),
        ("News user opens own keyframe", 200, lambda: news.get(f"{base}/frames/{own_path}").status_code),
        ("News user opens other-department keyframe", 403, lambda: news.get(f"{base}/frames/{other_path}").status_code),
        ("Anonymous keyframe request", 401, lambda: anon.get(f"{base}/frames/{own_path}").status_code),
        ("News user frame detail of other department", 403,
         lambda: news.post(f"{base}/api/search/frame_detail", json={"video_id": other_vid, "frame_id": 0}).status_code),
        ("News user calls administration", 403, lambda: news.get(f"{base}/api/admin/users").status_code),
        ("Administrator lists users", 200, lambda: admin.get(f"{base}/api/admin/users").status_code),
        ("Administrator without grant searches", "check",
         lambda: admin.post(f"{base}/api/search/collection", json={"query": "a person", "top_k": 50}).json()["count"] == 0),
        ("Archive manager lists collections", 200, lambda: manager.get(f"{base}/api/admin/collections").status_code),
        ("Anonymous search", 401, lambda: anon.post(f"{base}/api/search/collection", json={"query": "x"}).status_code),
    ]
    rows = []
    for name, expected, call in cases:
        try:
            observed = call()
        except Exception as exc:  # noqa: BLE001
            observed = f"error: {exc}"
        passed = observed is True if expected == "check" else observed == expected
        rows.append((name, "as described" if expected == "check" else expected, observed, "Pass" if passed else "Fail"))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://localhost:8088")
    ap.add_argument("--accounts", required=True)
    ap.add_argument("--repeat", type=int, default=30)
    ap.add_argument("--own", default="Keyframes/L21_V001/000000.webp|L21_V001")
    ap.add_argument("--other", default="Keyframes/L23_V001/000000.webp|L23_V001")
    ap.add_argument("--out", default="bench_out")
    args = ap.parse_args()

    accounts = json.loads(Path(args.accounts).read_text(encoding="utf-8"))
    sessions = {u: session_for(args.base, u, a["password"]) for u, a in accounts.items()}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    lat = latency(args.base, sessions["archive.manager"], args.repeat)
    lines = ["| Operation | p50 (s) | p95 (s) | Failure rate |", "|---|---|---|---|"]
    lines += [f"| {n} | {p50:.2f} | {p95:.2f} | {fail:.0%} |" for n, p50, p95, fail in lat]
    (out / "latency.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    samples = {"own": tuple(args.own.split("|")), "other": tuple(args.other.split("|")),
               "news_collections": {"L21", "L22", "L30"}}
    acc = access_matrix(args.base, sessions, samples)
    lines = ["| Case | Expected | Observed | Status |", "|---|---|---|---|"]
    lines += [f"| {n} | {e} | {o} | {s} |" for n, e, o, s in acc]
    (out / "access.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print((out / "latency.md").read_text(encoding="utf-8"))
    print((out / "access.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
