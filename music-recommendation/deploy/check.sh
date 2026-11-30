#!/usr/bin/env bash
# ============================================================
# 一键健康检查：容器状态、HTTP 健康接口、数据库连通
# 用法： bash deploy/check.sh
# ============================================================
set -euo pipefail

cd "$(dirname "$0")/.."

echo "==== 1. 容器状态 ===="
docker compose ps

echo
echo "==== 2. HTTP 健康接口 ===="
for path in / /actuator/health /login /song/search /recommend/daily /ranking; do
  CODE=$(curl -s -o /dev/null -w "%{http_code}" --max-time 8 "http://127.0.0.1:8080${path}" || echo "000")
  ICON="✅"
  [ "$CODE" = "000" ] && ICON="❌"
  [ "${CODE:0:1}" = "4" ] && ICON="⚠️"    # 401/403（如 admin 路径）也列出来
  echo "  $ICON $path  -> HTTP $CODE"
done

echo
echo "==== 3. 数据库 ===="
if docker ps --format '{{.Names}}' | grep -q '^music-db$'; then
  STATUS=$(docker inspect --format='{{.State.Health.Status}}' music-db 2>/dev/null || echo "unknown")
  echo "  music-db  health=$STATUS"
  if [ -f .env ]; then
    set -a; . .env; set +a
    docker exec music-db mysql -uroot -p"${DB_ROOT_PASSWORD}" -e \
      "SELECT 'users' AS tbl, COUNT(*) AS n FROM music_recommendation.users
       UNION ALL SELECT 'songs', COUNT(*) FROM music_recommendation.songs
       UNION ALL SELECT 'interactions', COUNT(*) FROM music_recommendation.user_song_interactions;" 2>/dev/null || true
  fi
else
  echo "  ❌ music-db 未运行"
fi

echo
echo "==== 4. 日志 tail ===="
docker compose logs --tail=15 --no-color app 2>/dev/null || true
