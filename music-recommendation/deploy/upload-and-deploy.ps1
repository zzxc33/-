# ============================================================
# Windows 端：把项目打包 → 上传到服务器 → 远程部署
#
# 使用前提：
#   1. 本机有 ssh/scp（Windows 10/11 默认自带 OpenSSH 客户端）
#      如果找不到：设置 → 应用 → 可选功能 → 添加 OpenSSH 客户端
#   2. 已用 ssh-keygen 生成密钥，公钥加到了服务器 ~/.ssh/authorized_keys
#      （密码登录也能用，只是每次会被问密码）
#
# 在 PowerShell 执行：
#   cd d:\代码项目\毕业设计\music-recommendation
#   powershell -ExecutionPolicy Bypass -File deploy\upload-and-deploy.ps1
# ============================================================
param(
  [Parameter(Mandatory=$true)]
  [string]$Server,                  # 服务器地址 e.g. 47.99.29.110

  [string]$User      = "root",      # 登录用户
  [int]    $Port     = 22,          # SSH 端口
  [string]$KeyFile   = "",          # 密钥文件路径（可选）
  [string]$RemoteDir = "/opt/music-recommendation",  # 服务器上的项目目录
  [switch]$SkipDockerInstall,       # 跳过服务器 Docker 安装（已装过）
  [switch]$OnlyUpload               # 只上传，不部署
)

$ErrorActionPreference = "Stop"
# 脚本在 deploy/ 子目录里，$ProjectRoot 要回到项目根目录
$ScriptDir   = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir
Set-Location $ProjectRoot

# ---------- 校验 ssh/scp/tar ----------
foreach ($tool in "ssh", "scp", "tar") {
  $found = Get-Command $tool -ErrorAction SilentlyContinue
  if (-not $found) {
    Write-Host "❌ 找不到 $tool" -ForegroundColor Red
    if ($tool -eq "tar") {
      Write-Host "   tar 是 Windows 10 1803+ 自带的。如果没有：" -ForegroundColor Red
      Write-Host "   设置 → 应用 → 可选功能 → 添加 OpenSSH 客户端" -ForegroundColor Red
      Write-Host "   或安装 Git for Windows 自带 tar" -ForegroundColor Red
    } else {
      Write-Host "   设置 → 应用 → 可选功能 → 添加 OpenSSH 客户端" -ForegroundColor Red
    }
    exit 1
  }
}

# ---------- 构建 SSH/SCP 参数 ----------
$sshBase = @("-p", $Port.ToString())
$scpBase = @("-P", $Port.ToString())
if ($KeyFile) {
  if (-not (Test-Path $KeyFile)) { Write-Host "❌ 密钥文件不存在：$KeyFile" -ForegroundColor Red; exit 1 }
  $sshBase += @("-i", $KeyFile)
  $scpBase += @("-i", $KeyFile)
}
$remote = "$User@$Server"

function Invoke-Remote {
  param([string]$Cmd, [int]$ExpectExit = 0)
  Write-Host "  ➜ $Cmd" -ForegroundColor DarkGray
  & ssh @sshBase "$remote" $Cmd
  if ($LASTEXITCODE -ne $ExpectExit) {
    Write-Host "❌ 远程命令失败（exit=$LASTEXITCODE）：$Cmd" -ForegroundColor Red
    exit 1
  }
}

# ---------- 1. 打包 ----------
Write-Host ""
Write-Host "==== [1/4] 本地打包 ====" -ForegroundColor Cyan
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$zip   = "deploy\upload-$stamp.zip"
if (Test-Path $zip) { Remove-Item $zip -Force }

# 用 tar（Windows 10+ 自带）打包，确保 ZIP 内部路径用正斜杠（Linux unzip 兼容）
# Compress-Archive 会把 deploy\* 解包成根目录文件且用反斜杠，Linux 上路径全错
$tarArgs = @(
  "-a", "-c", "-f", $zip,
  "--exclude=deploy/backup/*",
  "--exclude=deploy/upload-*.zip",
  "--exclude=.env",
  "--exclude=target",
  "--exclude=.git",
  "Dockerfile",
  ".dockerignore",
  ".env.example",
  "docker-compose.yml",
  "deploy",
  "src",
  "pom.xml"
)
& tar @tarArgs
if ($LASTEXITCODE -ne 0) { Write-Host "❌ tar 打包失败" -ForegroundColor Red; exit 1 }

$sizeMB = [math]::Round((Get-Item $zip).Length / 1MB, 2)
Write-Host "✅ 已打 zip：$zip  ($sizeMB MB)" -ForegroundColor Green

# ---------- 2. 上传 ----------
Write-Host ""
Write-Host "==== [2/4] 上传到 $remote`:$Port → $RemoteDir ====" -ForegroundColor Cyan
Invoke-Remote "mkdir -p $RemoteDir/deploy/backup"

& scp @scpBase $zip "$remote`:$RemoteDir/"
if ($LASTEXITCODE -ne 0) { Write-Host "❌ scp 失败" -ForegroundColor Red; exit 1 }
Write-Host "✅ 上传完成" -ForegroundColor Green

if ($OnlyUpload) {
  Write-Host "已按 -OnlyUpload 停止。解压并部署：ssh $remote  'cd $RemoteDir && unzip -o upload-$stamp.zip && bash deploy/init-project.sh'"
  exit 0
}

# ---------- 3. 解压 + 服务器 Docker ----------
Write-Host ""
Write-Host "==== [3/4] 服务器准备 ====" -ForegroundColor Cyan
# 只清 src/ 目录（避免残留旧的 class 文件），保留 deploy/backup/ 历史备份
Invoke-Remote "cd $RemoteDir && rm -rf src"
Invoke-Remote "cd $RemoteDir && unzip -o upload-$stamp.zip && chmod +x deploy/*.sh"
Invoke-Remote "cd $RemoteDir && rm -f upload-$stamp.zip"

if (-not $SkipDockerInstall) {
  $dockerOk = (& ssh @sshBase "$remote" "docker --version 2>/dev/null") 2>&1
  if ($LASTEXITCODE -ne 0) {
    Write-Host "服务器未检测到 Docker，开始安装..." -ForegroundColor Yellow
    Invoke-Remote "cd $RemoteDir && bash deploy/install-docker.sh"
  } else {
    Write-Host "服务器 Docker 已存在：$dockerOk" -ForegroundColor DarkGray
  }
}

# ---------- 4. 部署 ----------
Write-Host ""
Write-Host "==== [4/4] 部署 ====" -ForegroundColor Cyan
$hasEnv = (& ssh @sshBase "$remote" "test -f $RemoteDir/.env && echo YES || echo NO")
if ($hasEnv -match "YES") {
  Write-Host "已有 .env（数据会保留），调用 deploy.sh 滚动更新" -ForegroundColor DarkGray
  Invoke-Remote "cd $RemoteDir && bash deploy/deploy.sh"
} else {
  Write-Host "首次部署，调用 init-project.sh 初始化" -ForegroundColor DarkGray
  Invoke-Remote "cd $RemoteDir && bash deploy/init-project.sh"
}

Write-Host ""
$finalPort = (& ssh @sshBase "$remote" "bash -c 'grep -E \"^(HTTP_PORT|SERVER_PORT)=\" $RemoteDir/.env 2>/dev/null | cut -d= -f2 | head -1 | tr -d \" \"'" 2>$null)
if (-not $finalPort) { $finalPort = "80" }
Write-Host "🎉 完成！如果 Nginx 端口被云厂商安全组挡住，记得放行 $finalPort" -ForegroundColor Green
Write-Host "   服务器控制台：ssh $remote"
Write-Host "   实时日志：   ssh $remote  'cd $RemoteDir && docker compose logs -f app'"
