# 服务器部署说明（Docker Compose）

适用：一台 Linux 云服务器（2 核 2G 起，已安装 Docker 24+ 与 Compose 插件），对外开放 80 端口。

## 架构

```
浏览器 → Nginx(:80) → Spring Boot 应用(:8080) → MySQL(:3306, 仅内网)
```

- 应用镜像由 `Dockerfile` 多阶段构建（Maven 编译 → JRE 运行），无需在服务器安装 JDK/Maven。
- 数据库表结构由 `src/main/resources/schema.sql` 在 MySQL **首次启动**时自动执行。
- 生产 Profile（`application-prod.yml`）关闭了 SQL 自动初始化，重启应用不会清空数据。

## 首次部署

```bash
# 1. 上传项目（git clone 或 scp 整个 music-recommendation 目录）
cd music-recommendation

# 2. 生成环境变量文件并修改密码
cp .env.example .env
vim .env          # 必改 DB_ROOT_PASSWORD / DB_PASSWORD

# 3. 构建并启动
bash deploy/deploy.sh
```

启动完成后访问 `http://服务器公网IP/`。

默认账号（首次启动自动创建）：

| 账号 | 密码 | 角色 |
|---|---|---|
| admin | admin123 | 管理员 |
| user | user123 | 普通用户 |

> 正式对外前请通过数据库或后台修改默认密码。

## 常用命令

```bash
docker compose ps                 # 查看容器状态
docker compose logs -f app        # 查看应用日志
docker compose logs -f db         # 查看数据库日志
docker compose restart app        # 重启应用
docker compose down               # 停止（保留数据）
docker compose down -v            # 停止并删除数据卷（会清空数据库，重建表结构）
```

## 更新代码

```bash
git pull                          # 或重新上传源码
bash deploy/deploy.sh
```

脚本会重新构建应用镜像并滚动替换容器，MySQL 数据卷保持不变。

## 绑定域名与 HTTPS

1. 域名 A 记录指向服务器公网 IP。
2. 修改 `deploy/nginx.conf` 中 `server_name _;` 为你的域名，然后 `docker compose restart nginx`。
3. 申请证书（推荐在宿主机用 certbot，把证书目录挂载进 nginx 容器，或改用带自动签发能力的 Caddy 替换 nginx 服务）。

## 常见问题

- **app 容器反复重启**：先看 `docker compose logs app`。若是 `Communications link failure`，等 `db` 健康检查通过后会自动重连；仍失败则检查 `.env` 中 `DB_PASSWORD` 是否与数据库初始化时一致。
- **1G 内存小机器**：在 `.env` 中设置 `JAVA_OPTS=-Xmx384m -Dfile.encoding=UTF-8`。
- **改过 schema.sql 但表没更新**：初始化脚本只在数据库首次创建时执行，需要执行 `docker compose down -v` 重建（会丢数据）。
- **端口 80 被占用**：修改 `.env` 的 `HTTP_PORT`，例如 `HTTP_PORT=8081`。
