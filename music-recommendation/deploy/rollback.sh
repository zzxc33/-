#!/usr/bin/env bash
# ============================================================
# 回滚到上一个镜像版本
# 原理：每次 deploy.sh 会把当前 app 镜像另存为 app:prev
# 用法：bash deploy/rollback.sh
# ============================================================
set -euo pipefail

cd "$(dirname "$0")/.."

echo "==== 回滚前先做一份数据库备份 ===="
bash deploy/backup.sh

APP_IMG="music-recommendation-app"
PREV_IMG="${APP_IMG}:prev"

if ! docker image inspect "$PREV_IMG" >/dev/null 2>&1; then
  echo "❌ 找不到 $PREV_IMG，无法回滚"
  echo "   提示：必须先跑过一次 deploy.sh 才会自动保存 prev tag"
  exit 1
fi

# 当前镜像信息（仅供展示）
CURRENT_IMG=$(docker images --format '{{.Repository}}:{{.Tag}}' | grep -E "^${APP_IMG}:latest$" | head -1 || echo "unknown")

echo "当前镜像 : $CURRENT_IMG"
echo "回滚到   : $PREV_IMG"

# 停掉 app，把 prev 提升为 latest，然后用 --no-build 强制用现有镜像起
docker compose stop app
docker tag "$PREV_IMG" "${APP_IMG}:latest"
docker compose up -d --no-build app

# 健康检查：确认容器真的跑起来了
echo
sleep 3
APP_STATE=$(docker compose ps app --format '{{.State}}' 2>/dev/null || echo "unknown")
if [ "$APP_STATE" != "running" ]; then
  echo "❌ 回滚后 app 容器未 running (current=$APP_STATE)"
  docker compose logs --tail=30 --no-color app || true
  exit 1
fi
echo "    ✅ app 容器 running"

HTTP_OK=false
for i in $(seq 1 6); do
  CODE=$(curl -s -o /dev/null -w "%{http_code}" --max-time 3 http://127.0.0.1:8080/actuator/health 2>/dev/null || echo "000")
  if [ "$CODE" = "200" ]; then HTTP_OK=true; echo "    ✅ 健康检查 (HTTP 200)"; break; fi
  sleep 5
done
$HTTP_OK || echo "    ⚠️ 健康检查未通过，建议  bash deploy/check.sh  详细排查"

echo
echo "✅ 已回滚，当前状态："
docker compose ps
echo
echo "如需再回滚到更新版本：重新执行  bash deploy/deploy.sh"
