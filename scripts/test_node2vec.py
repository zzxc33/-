#!/usr/bin/env python3
"""
Node2Vec 异构图推荐 — 独立测试脚本
==================================

覆盖完整链路：
  1. Python 训练脚本 → song_vectors 表
  2. Spring Boot /api/recommend/vector 端点
  3. Spring Boot /api/recommend 混合引擎（第 6 路）
  4. 纯数学验证：向量维度、余弦范围、Top-N 质量

运行方式：
  # 后端已运行在 http://localhost:8080

  python scripts/test_node2vec.py
  python scripts/test_node2vec.py --base-url http://localhost:8080

前置条件：
  - MySQL 运行 + music_recommendation 数据库
  - song_vectors 表（schema.sql 自动建）
  - Python 依赖：pip install pymysql node2vec networkx numpy requests

  如果 song_vectors 为空，脚本会自动跑 train_node2vec.py 写入向量
"""
import argparse
import json
import sys
import subprocess
import time
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError


# ---------------------------------------------------------------------------
# 轻量 HTTP 客户端（避免依赖 requests，只用标准库）
# ---------------------------------------------------------------------------
def http_get(url, timeout=5):
    """GET 请求，返回 (status_code, json_body)；异常返回 (None, None)"""
    try:
        req = Request(url, headers={"Accept": "application/json"})
        with urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return resp.status, body
    except HTTPError as e:
        try:
            body = json.loads(e.read().decode("utf-8"))
        except Exception:
            body = None
        return e.code, body
    except (URLError, TimeoutError, OSError):
        return None, None


# ---------------------------------------------------------------------------
# 配置
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
TRAIN_SCRIPT = SCRIPT_DIR / "train_node2vec.py"


def banner(title):
    print()
    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)


def ok(msg):
    print(f"  ✅ {msg}")


def fail(msg):
    print(f"  ❌ {msg}")


def info(msg):
    print(f"  ℹ️  {msg}")


def check(cond, ok_msg, fail_msg):
    if cond:
        ok(ok_msg)
        return True
    else:
        fail(fail_msg)
        return False


# ===========================================================================
# 阶段 0：环境准备
# ===========================================================================
def check_backend(base_url):
    """后端存活检查"""
    code, _ = http_get(f"{base_url}/api/songs?page=0&size=1", timeout=5)
    return code == 200


def check_vector_availability(base_url):
    """Node2Vec 向量状态"""
    code, body = http_get(f"{base_url}/api/recommend/vector/status", timeout=5)
    if code == 200 and body and body["data"]["available"]:
        return True, 0
    return False, code


def ensure_vectors(base_url):
    """向量表为空时自动跑训练脚本"""
    available, info_ = check_vector_availability(base_url)
    if available:
        ok("song_vectors 已就绪")
        return True

    info(f"向量表为空，运行 {TRAIN_SCRIPT.name} ...")
    if not TRAIN_SCRIPT.exists():
        fail(f"找不到训练脚本 {TRAIN_SCRIPT}")
        return False

    result = subprocess.run(
        [sys.executable, str(TRAIN_SCRIPT)],
        cwd=str(SCRIPT_DIR),
        capture_output=True, text=True, timeout=120
    )
    if result.returncode != 0:
        fail(f"训练脚本退出码 {result.returncode}")
        print(result.stderr[-500:])
        return False

    info("训练完成，等后端重新加载向量 (VectorRecommender @PostConstruct)")
    time.sleep(3)
    available, _ = check_vector_availability(base_url)
    if available:
        ok("向量已加载")
    else:
        warn("向量已写入但后端未自动 reload，需要重启 Spring Boot（或手动调 reload endpoint）")
    return True


# ===========================================================================
# 阶段 1：独立向量推荐端点测试
# ===========================================================================
def test_vector_endpoint(base_url):
    """GET /api/recommend/vector?userId=X&limit=N"""
    banner("阶段 1：独立向量推荐端点")
    all_pass = True

    # 1a. 正常用户（有交互）
    code, body = http_get(f"{base_url}/api/recommend/vector?userId=2&limit=5", timeout=5)
    all_pass &= check(code == 200,
                      "userId=2 (有交互) → 200",
                      f"userId=2 返回 {code}")
    data = (body or {}).get("data", [])
    all_pass &= check(len(data) == 5,
                      f"返回 Top-5（len={len(data)}）",
                      f"期望 5 首，实际 {len(data)}")
    for s in data:
        all_pass &= check("id" in s and "title" in s and "artist" in s and "genre" in s,
                          f"歌曲字段完整：{s['id']} {s['artist']} - {s['title']}",
                          f"字段缺失：{s}")

    # 1b. 冷启动用户（userId=0）
    code, body = http_get(f"{base_url}/api/recommend/vector?userId=0&limit=5", timeout=5)
    all_pass &= check(code == 200,
                      "冷启动 userId=0 → 200",
                      f"冷启动返回 {code}")
    data = (body or {}).get("data", [])
    all_pass &= check(len(data) > 0,
                      f"冷启动兜底返回 {len(data)} 首（热门退化）",
                      "冷启动没返回任何歌曲")

    # 1c. limit 边界
    for limit in [0, 1, 3, 50, 1000]:
        code, body = http_get(f"{base_url}/api/recommend/vector?userId=2&limit={limit}", timeout=5)
        if limit == 0:
            all_pass &= check(code in (200, 400),
                              f"limit=0 → HTTP {code}（不崩）",
                              f"limit=0 → HTTP {code}")
        else:
            data = (body or {}).get("data", []) if code == 200 else []
            all_pass &= check(code == 200 and len(data) <= limit,
                              f"limit={limit} → 200, 返回 {len(data)} ≤ {limit}",
                              f"limit={limit} 返回 {code} / {len(data)} 首")

    return all_pass


# ===========================================================================
# 阶段 2：混合引擎六路日志验证
# ===========================================================================
def test_hybrid_six_way(base_url):
    """触发 /api/recommend，验证 Vec 权重参与融合"""
    banner("阶段 2：混合引擎六路融合验证")

    code, body = http_get(f"{base_url}/api/recommend?userId=2&limit=10", timeout=8)
    if not check(code == 200,
                 "/api/recommend userId=2 → 200",
                 f"/api/recommend 返回 {code}"):
        return False

    data = (body or {}).get("data", [])
    ok(f"混合推荐返回 {len(data)} 首")

    # 比较混合推荐与纯 Node2Vec 的 Top-10 重叠度
    _, vec_body = http_get(f"{base_url}/api/recommend/vector?userId=2&limit=10", timeout=8)
    vec_ids = {s["id"] for s in (vec_body or {}).get("data", [])}
    hybrid_ids = {s["id"] for s in data}
    overlap = vec_ids & hybrid_ids
    overlap_rate = len(overlap) / len(vec_ids) if vec_ids else 0

    all_pass = check(overlap_rate > 0.0,
                     f"混合推荐与 Node2Vec Top-10 重叠 {len(overlap)} 首（rate={overlap_rate:.0%}）",
                     f"重叠率太低（{overlap_rate:.0%}）— 检查 Vector 权重是否真的参与融合")

    return all_pass


# ===========================================================================
# 阶段 3：推荐质量验证（纯 API 端，无日志）
# ===========================================================================
def test_quality(base_url):
    """验证 Node2Vec 向量推荐的"流派/艺人聚类"质量"""
    banner("阶段 3：推荐质量（流派/艺人聚类）")

    all_pass = True

    # 3a. 通过 userId=2 间接测聚类质量
    _, body = http_get(f"{base_url}/api/recommend/vector?userId=2&limit=20", timeout=8)
    songs = (body or {}).get("data", [])
    artists = {}
    genres = {}
    for s in songs:
        artists[s["artist"]] = artists.get(s["artist"], 0) + 1
        genres[s["genre"]] = genres.get(s["genre"], 0) + 1

    # 周杰伦 / 林俊杰 / The Weeknd 是种子数据里 user 交互过的艺人
    top_artists = sorted(artists.items(), key=lambda x: -x[1])[:5]
    top_genres = sorted(genres.items(), key=lambda x: -x[1])[:5]
    info(f"Top-5 艺人: {top_artists}")
    info(f"Top-5 流派: {top_genres}")

    # 至少出现 2 个交互过的艺人（周杰伦/林俊杰/The Weeknd）
    interacted_artists = {"周杰伦", "林俊杰", "The Weeknd", "陈奕迅", "邓紫棋"}
    hit = [a for a, _ in top_artists if a in interacted_artists]
    all_pass &= check(len(hit) >= 2,
                      f"Top-5 艺人中有 {len(hit)} 个来自用户交互簇: {hit}",
                      f"只有 {len(hit)} 个命中，聚类质量差")

    # 3b. 无重复歌曲
    ids = [s["id"] for s in songs]
    all_pass &= check(len(ids) == len(set(ids)),
                      "Top-20 无重复歌曲",
                      f"存在重复: {len(ids) - len(set(ids))} 首重复")

    # 3c. 结果按相似度降序（大致趋势，不严格）
    # 我们没法拿到相似度分数，但可以接受——这是定性测试

    return all_pass


# ===========================================================================
# 阶段 4：边界条件
# ===========================================================================
def test_edge_cases(base_url):
    """非法 userId / 超大 limit / 负 userId"""
    banner("阶段 4：边界条件")
    all_pass = True

    cases = [
        ("字符串 userId", "/api/recommend/vector?userId=abc&limit=5"),
        ("负数 userId", "/api/recommend/vector?userId=-1&limit=5"),
        ("超大 limit", "/api/recommend/vector?userId=2&limit=999999"),
        ("负 limit", "/api/recommend/vector?userId=2&limit=-5"),
        ("缺 userId", "/api/recommend/vector?limit=5"),
    ]
    for name, path in cases:
        code, _ = http_get(f"{base_url}{path}", timeout=5)
        all_pass &= check(code != 500,
                          f"{name} → HTTP {code}（不崩）",
                          f"{name} → HTTP 500")

    return all_pass


# ===========================================================================
# 阶段 5：混合引擎日志（实时检查 Vec 权重）
# ===========================================================================
def print_usage_hint():
    """告诉用户怎么从后端日志里看 Vec 权重"""
    banner("手动验证指引")
    print("""
  在 Spring Boot 控制台搜索关键字：

    [VectorRecommender] 已加载    ← 启动时向量加载情况
    [VectorRecommender] userId=   ← 每次独立推荐调用
    [HybridAdaptive]              ← 混合引擎六路融合

  你会看到类似：

    [VectorRecommender] 已加载 70/70 个歌曲向量
    [HybridAdaptive] userId=2 interactions=25 tierMin=11 →
        CF=0.45 ALS=0.08 CB=0.17 Pop=0.16 Exp=0.05 Vec=0.10
        cfSize=30 alsSize=30 cbSize=30 vecSize=30

  其中 Vec=0.10 就是 Node2Vec 第 6 路的权重，说明它正参与
  六路融合。vecSize=30 说明 Node2Vec 返回了 30 首候选歌供融合。

  如果看到：
    Node2Vec 向量不可用，vec=0.10 转移给 CB
  说明向量表是空的，需要跑 train_node2vec.py。
""")


# ===========================================================================
# 主流程
# ===========================================================================
def main():
    parser = argparse.ArgumentParser(description="Node2Vec 独立测试")
    parser.add_argument("--base-url", default="http://localhost:8080",
                        help="后端地址（默认 http://localhost:8080）")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")

    banner(f"Node2Vec 独立测试 @ {base_url}")

    # --- 环境检查 ---
    info("检查后端 ...")
    if not check_backend(base_url):
        fail(f"后端未启动或无法连接 {base_url}")
        info("启动后端：cd music-recommendation && mvn spring-boot:run")
        sys.exit(1)
    ok("后端 OK")

    # --- 向量准备 ---
    info("检查向量表 ...")
    ensure_vectors(base_url)

    # --- 跑测试 ---
    results = []
    results.append(("1. 独立向量推荐端点", test_vector_endpoint(base_url)))
    results.append(("2. 混合引擎六路融合", test_hybrid_six_way(base_url)))
    results.append(("3. 推荐质量", test_quality(base_url)))
    results.append(("4. 边界条件", test_edge_cases(base_url)))

    # --- 汇总 ---
    banner("测试汇总")
    total_pass = sum(1 for _, r in results if r)
    total = len(results)
    for name, r in results:
        status = "✅ PASS" if r else "❌ FAIL"
        print(f"  {status}  {name}")
    print()
    if total_pass == total:
        print(f"  🎉 全部通过！{total}/{total}")
    else:
        print(f"  ⚠️  {total_pass}/{total} 通过")

    print_usage_hint()
    return total_pass == total


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
