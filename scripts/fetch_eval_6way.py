# -*- coding: utf-8 -*-
"""
fetch_eval_6way.py — 调 admin 评估端点，保存六路真实评估数据到 docs/

用法：python scripts/fetch_eval_6way.py
前提：后端运行在 http://localhost:8080
输出：docs/eval-holdout-6way.json + docs/eval-cold-start-6way.json
"""
import json
import os
import tempfile
import urllib.request

BASE = "http://localhost:8080"
DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")


def authed_get(path, timeout=300):
    token_path = os.path.join(tempfile.gettempdir(), "admin_token.txt")
    with open(token_path, encoding="ascii") as f:
        token = f.read().strip()
    req = urllib.request.Request(
        BASE + path,
        headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    jobs = [
        ("eval-holdout-6way", "/admin/api/recommend/evaluate"),
        ("eval-cold-start-6way", "/admin/api/recommend/evaluate/cold-start"),
    ]
    for name, path in jobs:
        print(f"[fetch] {path} ...", flush=True)
        body = authed_get(path)
        out = os.path.join(DOCS, f"{name}.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(body, f, ensure_ascii=False, indent=2)
        d = body["data"]
        print(f"  saved -> {out}  totalMs={d['totalMs']}")
        for a in d["algorithms"]:
            print(
                f"  {a['algorithm']:24s} "
                f"P@10={a['precision@10']:.3f} R@10={a['recall@10']:.3f} "
                f"N@5={a['ndcg@5']:.3f} N@10={a['ndcg@10']:.3f}"
            )


if __name__ == "__main__":
    main()
