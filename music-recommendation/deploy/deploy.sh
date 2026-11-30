#!/usr/bin/env bash
# ============================================================
# 服务器端一键更新 / 重启脚本
# - 如果当前已有 music-recommendation-app:latest，先另存为 :prev 用于回滚
# - 重新 build + compose up -d 滚动替换
# 用法：bash deploy/deploy.sh
# ============================================================
set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  echo "❌ 缺少 .env 文件，请先执行："
  echo "   bash deploy/init-project.sh   （首次）"
  echo "   或  cp .env.example .env && 修改密码"
  exit 1
fi

if ! docker compose version >/dev/null 2>&1; then
  echo "❌ docker compose 不可用，请先执行："
  echo "   bash deploy/install-docker.sh"
  exit 1
fi

APP_IMG="music-recommendation-app"

echo "[1/4] 备份当前镜像（若存在）为 ${APP_IMG}:prev"
if docker image inspect "${APP_IMG}:latest" >/dev/null 2>&1; then
  docker tag "${APP_IMG}:latest" "${APP_IMG}:prev"
  echo "    已保存 prev tag"
else
  echo "    首次部署，无 prev 可保存"
fi

echo "[2/4] 拉取基础镜像"
docker compose pull db nginx 2>/dev/null || true

echo "[3/4] 构建应用镜像"
docker compose build --progress=plain app

echo "[4/4] 启动 / 更新容器"
docker compose up -d --remove-orphans

# 确认 app 容器真的跑起来了，不是 Exited/Created
echo
sleep 3
APP_STATE=$(docker compose ps app --format '{{.State}}' 2>/dev/null || echo "unknown")
if [ "$APP_STATE" != "running" ]; then
  echo "❌ app 容器未处于 running 状态 (current=$APP_STATE)"
  echo "    最近 30 行日志："
  docker compose logs --tail=30 --no-color app || true
  echo "    尝试恢复：docker compose logs -f app"
  exit 1
fi
echo "    ✅ app 容器 running"

# HTTP 健康检查（最多 60 秒）
echo
echo "==== 健康检查（最多 60 秒） ===="
for i in $(seq 1 12); do
  HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" --max-time 3 http://127.0.0.1:8080/actuator/health 2>/dev/null || true)
  if [ "$HTTP_CODE" = "200" ]; then
    echo "    ✅ app 健康 (HTTP 200)"
    break
  fi
  sleep 5
done

echo
docker compose ps
echo
PUBLIC_IP=$(curl -s https://api.ipify.org 2>/dev/null || hostname -I 2>/dev/null | awk '{print $1}')
HTTP_PORT=$(grep '^HTTP_PORT=' .env | cut -d= -f2 | tr -d ' '); [ -z "$HTTP_PORT" ] && HTTP_PORT=80
echo "🎉 访问地址：http://${PUBLIC_IP}:${HTTP_PORT}/"
echo
echo "常用命令："
echo "  bash deploy/check.sh      健康检查"
echo "  bash deploy/backup.sh     数据库备份"
echo "  bash deploy/rollback.sh   回滚到上一版"
echo "  docker compose logs -f app"
