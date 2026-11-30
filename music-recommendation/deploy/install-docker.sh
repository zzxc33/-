#!/usr/bin/env bash
# ============================================================
# 服务器一键安装 Docker + Compose 插件
# 支持：Ubuntu / Debian / CentOS 7+/8+ / Rocky / AlmaLinux / Fedora
# 用法（在 root 下执行，或带 sudo）：
#   bash install-docker.sh
# ============================================================
set -euo pipefail

echo "==== 检测系统 ===="
OS="unknown"
if [ -f /etc/os-release ]; then
  . /etc/os-release
  OS="$ID"
  OS_VER="$VERSION_ID"
fi

echo "系统：$OS $OS_VER"

if ! command -v curl &>/dev/null; then
  echo "安装 curl ..."
  case "$OS" in
    ubuntu|debian)        apt-get update -y && apt-get install -y ca-certificates curl gnupg lsb-release ;;
    centos|rhel|rocky|almalinux) yum install -y curl ;;
    fedora)               dnf install -y curl ;;
    *) echo "不支持的系统：$OS" ; exit 1 ;;
  esac
fi

if command -v docker &>/dev/null; then
  echo "Docker 已安装：$(docker --version)"
else
  echo "==== 通过官方脚本安装 Docker ===="
  curl -fsSL https://get.docker.com | bash -s docker --mirror Aliyun
fi

if command -v docker &>/dev/null; then
  echo "Docker 版本：$(docker --version)"
else
  echo "❌ Docker 安装失败，请手动排查"
  exit 1
fi

# 启用自启 + 当前用户免 sudo 运行（如果不是 root）
systemctl enable docker 2>/dev/null || true
if [ "$(id -u)" -ne 0 ]; then
  usermod -aG docker "$USER" 2>/dev/null || true
  echo "当前用户已加入 docker 组，执行 newgrp docker 或重新登录后生效"
fi

# Compose 插件
if docker compose version &>/dev/null; then
  echo "Docker Compose 插件已可用：$(docker compose version)"
else
  echo "安装 Compose 插件 ..."
  COMPOSE_VER=$(curl -sI https://github.com/docker/compose/releases/latest | awk -F'/' '/location:/{print $NF}' | tr -d '\r')
  [ -z "$COMPOSE_VER" ] && COMPOSE_VER="v2.24.0"
  mkdir -p /usr/local/lib/docker/cli-plugins
  curl -SL "https://github.com/docker/compose/releases/download/${COMPOSE_VER}/docker-compose-linux-$(uname -m)" \
    -o /usr/local/lib/docker/cli-plugins/docker-compose
  chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
  echo "Compose 插件：$(docker compose version)"
fi

echo
echo "==== 开放防火墙端口 ===="
if command -v ufw &>/dev/null && ufw status | grep -q "Status: active"; then
  ufw allow 80/tcp || true
  ufw allow 443/tcp || true
  echo "ufw：已放行 80/443"
fi
if command -v firewall-cmd &>/dev/null && firewall-cmd --state 2>/dev/null | grep -q running; then
  firewall-cmd --permanent --add-service=http   || true
  firewall-cmd --permanent --add-service=https  || true
  firewall-cmd --reload || true
  echo "firewalld：已放行 80/443"
fi

echo
echo "==== 完成 ===="
echo "下一步：把项目上传到服务器，然后执行  ./deploy/run-all.sh"
