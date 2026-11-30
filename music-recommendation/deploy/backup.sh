#!/usr/bin/env bash
# ============================================================
# 数据库自动备份（docker exec mysqldump）
# 默认保留最近 7 份，放 deploy/backup/
# 用法：
#   bash deploy/backup.sh              # 手动一次
#   crontab -e 加一行：                 # 每天凌晨 3 点
#   0 3 * * * /path/to/music-recommendation/deploy/backup.sh >> /var/log/music-backup.log 2>&1
# ============================================================
set -euo pipefail

cd "$(dirname "$0")/.."

BACKUP_DIR="deploy/backup"
mkdir -p "$BACKUP_DIR"

TIMESTAMP=$(date +%Y%m%d-%H%M%S)
OUT="$BACKUP_DIR/backup-$TIMESTAMP.sql.gz"

echo "==== 备份 music_recommendation → $OUT ===="

if ! docker ps --format '{{.Names}}' | grep -q '^music-db$'; then
  echo "❌ music-db 容器没在运行"
  exit 1
fi

# 读密码
if [ -f .env ]; then
  set -a; . .env; set +a
else
  echo "❌ 缺 .env"
  exit 1
fi

docker exec music-db sh -c \
  "mysqldump -uroot -p'${DB_ROOT_PASSWORD}' --single-transaction --routines --triggers music_recommendation" \
  | gzip > "$OUT"

echo "✅ $(du -h "$OUT" | cut -f1)"

# 保留最近 7 份
cd "$BACKUP_DIR"
ls -t backup-*.sql.gz | tail -n +8 | xargs -r rm -f
echo "已保留最近 7 份，清理旧备份"

echo
echo "恢复示例（慎用！会覆盖当前数据）："
echo "  docker exec -i music-db mysql -uroot -p\${DB_ROOT_PASSWORD} -e \"DROP DATABASE music_recommendation; CREATE DATABASE music_recommendation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;\""
echo "  gunzip < $OUT | docker exec -i music-db mysql -uroot -p\${DB_ROOT_PASSWORD} --default-character-set=utf8mb4 music_recommendation"
