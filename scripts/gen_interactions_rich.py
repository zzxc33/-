# -*- coding: utf-8 -*-
"""
gen_interactions_rich.py — 为音乐推荐系统增量扩充"用户听歌/点赞"交互数据

与 gen_data.py 的区别：
- gen_data.py：新建 46 用户 + DELETE 全部交互后重建（幂等但破坏既有数据）
- 本脚本：**不新建用户、不删除任何既有数据**，只对现有种子用户增量补充交互

策略（让 CF/ALS/Node2Vec 有结构信号）：
1. 种子用户 = users 表 id 2..48（user / qa_xxx / user07~user48，共 47 个）
   - admin(1)、sparse01~05(49-53)、新注册/测试用户(54+) 一律不动（保留冷启动/稀疏场景）
2. 结构化偏好：8 个偏好群组（每群 5-6 用户共享 1-3 个主喜欢流派），
   同组用户有共同流派 → 组内高相似（User-CF 找得到相似用户、Item-CF 有共现结构）
3. 每个用户：交互数补足到 30~48 首不重复歌曲（唯一约束 uk_user_song 保证一行一歌）
   - ~85% 来自用户主流派候选集，~15% 长尾随机（优先覆盖当前无交互的歌曲，保证 143/143 全覆盖）
   - play_count 1~20（幂律分布体现听歌强度），点赞比例 20%~40%（偏好歌 35%、长尾 12%）
4. 写入：纯 INSERT（已排除用户已有歌曲），不破坏 UNIQUE(user_id, song_id) 约束
5. 同步用 GREATEST 合并更新 songs.play_count / like_count 聚合字段（不覆盖原种子值）

运行：python gen_interactions_rich.py   （需要 PyMySQL）
"""
import pymysql
import random
from datetime import datetime, timedelta

random.seed(20261023)

DB = pymysql.connect(host='localhost', port=3306,
                     user='root', password='123',
                     database='music_recommendation',
                     charset='utf8mb4', autocommit=True,
                     cursorclass=pymysql.cursors.DictCursor)

# ========== 1. 读取歌曲 / 用户 ==========
with DB.cursor() as cur:
    cur.execute("SELECT id, genre FROM songs ORDER BY id")
    songs = cur.fetchall()
    cur.execute("SELECT id, username, favorite_genre FROM users ORDER BY id")
    users = cur.fetchall()

ALL_SONG_IDS = [s['id'] for s in songs]
GENRE_SONGS = {}
for s in songs:
    GENRE_SONGS.setdefault(s['genre'], []).append(s['id'])
print(f"📀 歌曲 {len(ALL_SONG_IDS)} 首；流派分布：")
for g, ids in sorted(GENRE_SONGS.items(), key=lambda x: -len(x[1])):
    print(f"   {g}: {len(ids)} 首")

# 当前无任何交互的歌（长尾优先覆盖，保证 143/143）
with DB.cursor() as cur:
    cur.execute("SELECT DISTINCT song_id FROM user_song_interactions")
    interacted = {r['song_id'] for r in cur.fetchall()}
no_interact_songs = [sid for sid in ALL_SONG_IDS if sid not in interacted]
print(f"  当前有交互的歌 {len(interacted)} 首，无交互 {len(no_interact_songs)} 首（长尾优先补）")

# ========== 2. 定义 8 个偏好群组（每用户 1-3 个主喜欢流派） ==========
GROUPS = [
    {'name': '流行民谣', 'genres': ['流行', '民谣']},
    {'name': '摇滚民谣', 'genres': ['摇滚', '民谣']},
    {'name': '流行电子', 'genres': ['流行', '电子']},
    {'name': '古风流行', 'genres': ['古风', '流行']},
    {'name': '轻音乐古典', 'genres': ['轻音乐', '古典']},
    {'name': '电子摇滚', 'genres': ['电子', '摇滚']},
    {'name': '流行影视R&B', 'genres': ['流行', '影视原声', 'R&B']},
    {'name': '民谣乡村爵士', 'genres': ['民谣', '乡村', '爵士']},
]
for g in GROUPS:
    g['song_ids'] = []
    for gn in g['genres']:
        g['song_ids'].extend(GENRE_SONGS.get(gn, []))
    g['song_ids'] = list(set(g['song_ids']))
    print(f"   群组 {g['name']}: {len(g['song_ids'])} 首候选 [{','.join(g['genres'])}]")

# ========== 3. 选种子用户（id 2..48，不含 admin/稀疏/新注册） ==========
seed_users = [u for u in users if 2 <= u['id'] <= 48]
print(f"\n👥 种子用户 {len(seed_users)} 个（id 2~48），轮转分到 {len(GROUPS)} 个偏好群组")

for i, u in enumerate(seed_users):
    u['group'] = GROUPS[i % len(GROUPS)]

# 已注册但交互为空的用户（用于报告）
with DB.cursor() as cur:
    cur.execute("""SELECT u.id, u.username, COUNT(i.id) c FROM users u
                   LEFT JOIN user_song_interactions i ON i.user_id = u.id
                   GROUP BY u.id, u.username ORDER BY u.id""")
    cur_existing = {r['id']: r['c'] for r in cur.fetchall()}

# ========== 4. 生成交互（增量：只补用户没有的歌） ==========
base_time = datetime.now()
TARGET_MIN, TARGET_MAX = 30, 48          # 每用户交互总数目标区间（任务要求 15~50，取偏上）
PREFER_RATIO = 0.85                      # 偏好流派歌占比
INSERT_SQL = """INSERT INTO user_song_interactions
                (user_id, song_id, play_count, is_liked, last_played_at, liked_at, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)"""

rows = []
per_user = []
with DB.cursor() as cur:
    for u in seed_users:
        uid = u['id']
        cur.execute("SELECT song_id FROM user_song_interactions WHERE user_id = %s", (uid,))
        have = {r['song_id'] for r in cur.fetchall()}
        group = u['group']
        pref_pool = [s for s in group['song_ids'] if s not in have]
        other_pool = [s for s in ALL_SONG_IDS if s not in have and s not in group['song_ids']]
        # 长尾优先：无交互的歌排前面
        other_pool.sort(key=lambda s: 0 if s in no_interact_songs else 1)

        target = random.randint(TARGET_MIN, TARGET_MAX)
        n_new = max(0, target - len(have))
        if n_new == 0:
            per_user.append((uid, u['username'], 0, len(have), 0, 0))
            continue

        n_prefer = int(n_new * PREFER_RATIO)
        n_explore = n_new - n_prefer
        pick_prefer = random.sample(pref_pool, min(n_prefer, len(pref_pool)))
        # 探索歌不足时用偏好歌补足
        n_exp = min(n_explore, len(other_pool))
        pick_explore = random.sample(other_pool, n_exp)
        deficit = n_new - len(pick_prefer) - len(pick_explore)
        if deficit > 0:
            rest = [s for s in pref_pool if s not in pick_prefer]
            pick_prefer.extend(random.sample(rest, min(deficit, len(rest))))

        liked_cnt = 0
        for sid in pick_prefer + pick_explore:
            # 播放次数：幂律 1~20（体现听歌强度差异）
            pc = max(1, min(20, int(random.paretovariate(1.8) * 2.5)))
            is_prefer = sid in group['song_ids']
            like_prob = 0.35 if is_prefer else 0.12
            liked = 1 if random.random() < like_prob else 0
            liked_cnt += liked
            days_ago = random.randint(0, 60)
            last_played = base_time - timedelta(days=days_ago, hours=random.randint(0, 23))
            liked_at = (last_played - timedelta(days=random.randint(0, 6))) if liked else None
            rows.append((uid, sid, pc, liked, last_played, liked_at, last_played))

        per_user.append((uid, u['username'], n_new, len(have) + n_new, liked_cnt, n_new - liked_cnt))

print(f"\n🎵 准备写入 {len(rows)} 条新交互（增量，不删除既有 {sum(cur_existing.values())} 条）")
with DB.cursor() as cur:
    cur.executemany(INSERT_SQL, rows)
print("✅ 交互写入完成")

# ========== 5. 同步 songs 聚合字段（GREATEST 合并，不覆盖原种子值） ==========
with DB.cursor() as cur:
    cur.execute("""UPDATE songs s
                   JOIN (SELECT song_id, SUM(play_count) pc, SUM(is_liked) lc
                         FROM user_song_interactions GROUP BY song_id) t ON s.id = t.song_id
                   SET s.play_count = GREATEST(s.play_count, t.pc),
                       s.like_count = GREATEST(s.like_count, t.lc)""")
print("✅ songs.play_count / like_count 聚合已合并更新")

# ========== 6. 最终统计 ==========
with DB.cursor() as cur:
    cur.execute("SELECT COUNT(*) FROM user_song_interactions"); total = cur.fetchone()['COUNT(*)']
    cur.execute("SELECT COUNT(DISTINCT user_id) FROM user_song_interactions"); au = cur.fetchone()['COUNT(DISTINCT user_id)']
    cur.execute("SELECT COUNT(DISTINCT song_id) FROM user_song_interactions"); asg = cur.fetchone()['COUNT(DISTINCT song_id)']
    cur.execute("""SELECT user_id, COUNT(*) n, SUM(play_count) pc, SUM(is_liked) lk
                   FROM user_song_interactions GROUP BY user_id HAVING user_id BETWEEN 2 AND 48""")
    dist = cur.fetchall()
    cur.execute("SELECT song_id, SUM(play_count) pc, SUM(is_liked) lk FROM user_song_interactions GROUP BY song_id")
    song_dist = cur.fetchall()

print(f"\n========== 数据扩充完成 ==========")
print(f"交互总数: {total}（扩充前 1131，新增 {len(rows)}）")
print(f"活跃用户: {au}  有交互歌曲: {asg}/{len(ALL_SONG_IDS)}")
pl = [r['pc'] for r in dist]
lk = [r['lk'] for r in dist]
print(f"种子用户播放数: min={min(pl)} max={max(pl)} avg={sum(pl)/len(pl):.1f}")
print(f"种子用户点赞数: min={min(lk)} max={max(lk)} avg={sum(lk)/len(lk):.1f}  点赞率≈{sum(lk)/sum(pl)*100:.1f}%")
print(f"种子用户交互数: min={min(r['n'] for r in dist)} max={max(r['n'] for r in dist)} avg={sum(r['n'] for r in dist)/len(dist):.1f}")
pc_by_song = sorted([r['pc'] for r in song_dist])
print(f"歌曲播放覆盖: {len(song_dist)} 首有交互（无交互歌曲: {len(ALL_SONG_IDS)-len(song_dist)} 首）")
print("\n每用户新增分布（uid username 新增 总数 点赞 未赞）:")
for uid, uname, n_new, total_n, lk, nlk in per_user:
    gn = seed_users[uid - 2]['group']['name'] if 2 <= uid <= 48 else '-'
    print(f"  {uid:3d} {uname:10s} +{n_new:2d} → {total_n:2d}  [赞{lk:2d}] [{gn}]")

DB.close()
print("\n✅ 数据库已更新！")
