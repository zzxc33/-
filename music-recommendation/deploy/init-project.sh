#!/usr/bin/env bash
# ============================================================
# 服务器首次初始化：生成 .env、做目录权限、首次构建
# 用法：
#   bash deploy/init-project.sh
# ============================================================
set -euo pipefail

cd "$(dirname "$0")/.."
APP_DIR="$(pwd)"
echo "应用目录：$APP_DIR"

echo "==== 0. 检查 Docker ===="
command -v docker &>/dev/null || { echo "请先跑  bash deploy/install-docker.sh"; exit 1; }
docker compose version || { echo "请先跑  bash deploy/install-docker.sh"; exit 1; }

echo "==== 1. 生成 .env ===="
if [ ! -f .env ]; then
  cp .env.example .env
  # 自动生成随机强密码
  ROOT_PW=$(openssl rand -base64 16 2>/dev/null | tr -dc A-Za-z0-9 | head -c 16 || echo "RootPass$(date +%s)")
  APP_PW=$(openssl rand -base64 16 2>/dev/null | tr -dc A-Za-z0-9 | head -c 16 || echo "AppPass$(date +%s)")
  sed -i.bak \
    -e "s/change-me-root/$ROOT_PW/" \
    -e "s/change-me-app/$APP_PW/" \
    .env
  rm -f .env.bak
  echo "✅ 已生成随机密码，写进 .env："
  echo "   DB_ROOT_PASSWORD = $ROOT_PW"
  echo "   DB_PASSWORD      = $APP_PW"
else
  echo ".env 已存在，跳过。如需重置请手动修改。"
fi

# 打印当前端口（方便知道扫哪个）
HTTP_PORT=$(grep '^HTTP_PORT=' .env | cut -d= -f2 | tr -d ' ')
[ -z "$HTTP_PORT" ] && HTTP_PORT=80
echo "对外端口：$HTTP_PORT"

echo
echo "==== 2. 权限准备 ===="
# 给 MySQL 初始化脚本加读权限（容器内 mysql 用户需要）
chmod 644 src/main/resources/schema.sql || true
# 给 compose / nginx 配置加读权限
chmod 644 docker-compose.yml deploy/nginx.conf .env.example 2>/dev/null || true

echo
echo "==== 3. 预拉取 MySQL / Nginx 基础镜像 ===="
docker compose pull db nginx 2>/dev/null || docker compose pull --quiet db nginx || true

echo
echo "==== 4. 开始构建 & 启动 ===="
docker compose build --progress=plain app
docker compose up -d --remove-orphans

echo
echo "==== 5. 等待服务就绪 ===="
echo "数据库健康检查（最多 90 秒）..."
for i in $(seq 1 18); do
  if docker inspect --format='{{.State.Health.Status}}' music-db 2>/dev/null | grep -q healthy; then
    echo "✅ db 健康"
    break
  fi
  sleep 5
done

echo "应用健康检查（最多 120 秒）..."
for i in $(seq 1 24); do
  HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8080/actuator/health 2>/dev/null || true)
  if [ "$HTTP_CODE" = "200" ]; then
    echo "✅ app 健康 (HTTP $HTTP_CODE)"
    break
  fi
  sleep 5
done

echo
echo "==== 6. 当前状态 ===="
docker compose ps
echo
PUBLIC_IP=$(curl -s https://api.ipify.org 2>/dev/null || hostname -I 2>/dev/null | awk '{print $1}')
echo "🎉 部署完成：http://${PUBLIC_IP}:${HTTP_PORT}/"
echo
echo "默认账号 admin / admin123   user / user123  （请尽快改密码）"
echo "日志： docker compose logs -f app"
echo "备份： bash deploy/backup.sh"
echo "重启： bash deploy/deploy.sh"
