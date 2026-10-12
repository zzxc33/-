"""快速评估：调 admin/api/recommend/evaluate 两个端点，提取核心指标"""
import json, sys, time
from urllib.request import urlopen, Request
from urllib.error import HTTPError

def get(path, timeout=180):
    url = f"http://localhost:8080{path}"
    try:
        req = Request(url, headers={"Accept": "application/json"})
        with urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except HTTPError as e:
        return e.code, None
    except Exception as e:
        return None, str(e)

t0 = time.time()
print(f"[eval] Hold-Out 20% 全量评估 ... ", flush=True)
code, body = get("/admin/api/recommend/evaluate", timeout=180)
t1 = time.time()
print(f"  → HTTP {code}, 耗时 {t1-t0:.1f}s", flush=True)

if code == 200 and body:
    data = body.get("data", {})
    print(f"\n方法: {data.get('method', 'N/A')}")
    print(f"总耗时: {data.get('totalMs', '?')} ms\n")
    for alg in data.get("algorithms", []):
        name = alg.get("algorithm", "?")
        p5 = alg.get("precision@5", 0)
        p10 = alg.get("precision@10", 0)
        r5 = alg.get("recall@5", 0)
        r10 = alg.get("recall@10", 0)
        n5 = alg.get("ndcg@5", 0)
        n10 = alg.get("ndcg@10", 0)
        dur = alg.get("durationMs", 0)
        print(f"  {name:20s}  P@5={p5:.3f} P@10={p10:.3f}  R@5={r5:.3f} R@10={r10:.3f}  N@5={n5:.3f} N@10={n10:.3f}  ({dur}ms)")

t0 = time.time()
print(f"\n[eval] Cold-Start 冷启动模拟 ... ", flush=True)
code2, body2 = get("/admin/api/recommend/evaluate/cold-start", timeout=180)
t1 = time.time()
print(f"  → HTTP {code2}, 耗时 {t1-t0:.1f}s", flush=True)

if code2 == 200 and body2:
    data = body2.get("data", {})
    print(f"\n方法: {data.get('method', 'N/A')}")
    print(f"总耗时: {data.get('totalMs', '?')} ms\n")
    for alg in data.get("algorithms", []):
        name = alg.get("algorithm", "?")
        p5 = alg.get("precision@5", 0)
        p10 = alg.get("precision@10", 0)
        r5 = alg.get("recall@5", 0)
        r10 = alg.get("recall@10", 0)
        n5 = alg.get("ndcg@5", 0)
        n10 = alg.get("ndcg@10", 0)
        dur = alg.get("durationMs", 0)
        print(f"  {name:25s}  P@5={p5:.3f} P@10={p10:.3f}  R@5={r5:.3f} R@10={r10:.3f}  N@5={n5:.3f} N@10={n10:.3f}  ({dur}ms)")
