#!/usr/bin/env bash
# ============================================================
# 服务器端总入口：一条命令完成 Docker 安装 + 首次部署 / 更新
#   bash deploy/run-all.sh
#   SKIP_DOCKER=1 bash deploy/run-all.sh      # 已装 Docker
# ============================================================
set -euo pipefail
cd "$(dirname "$0")/.."

echo "========== music-recommendation 一键部署 =========="
echo "时间：$(date)"

# 1. Docker
if ! docker compose version &>/dev/null; then
  if [ "${SKIP_DOCKER:-0}" = "1" ]; then
    echo "⚠️ 跳过 Docker 安装但检测不到 docker compose，请手动处理"
    exit 1
  fi
  echo
  echo "[1/3] 安装 Docker + Compose 插件"
  bash deploy/install-docker.sh
else
  echo "[1/3] Docker 已就绪：$(docker --version)  ·  $(docker compose version)"
fi

# 2. 首次 vs 更新
if [ -f .env ] && docker compose ps --format '{{.Name}}' 2>/dev/null | grep -q music; then
  echo "[2/3] 检测到已有部署，滚动更新"
  bash deploy/deploy.sh
else
  echo "[2/3] 首次部署"
  bash deploy/init-project.sh
fi

# 3. 健康检查
echo
echo "[3/3] 最终健康检查"
bash deploy/check.sh
echo
echo "========== 完成 =========="
