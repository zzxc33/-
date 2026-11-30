"""v3 修复 cookie 注入 + 更准确的截图。"""
import os, sys, time, subprocess, re, http.cookiejar, urllib.request, urllib.parse, json

sys.path.insert(0, r"d:\代码项目\毕业设计\scripts\_pydeps")
OUT = r"d:\代码项目\毕业设计\scripts\screenshots"
BASE = "http://localhost:8080"
JAVA = r"C:\Program Files\Eclipse Adoptium\jdk-22.0.2.9-hotspot\bin\java.exe"
JAR = r"d:\代码项目\毕业设计\music-recommendation\target\music-recommendation-1.0.0.jar"

os.system('taskkill /F /IM java.exe 2>NUL')
time.sleep(1.5)

with open(os.path.join(OUT, "_boot.log"), "w", encoding="utf-8") as fout, \
     open(os.path.join(OUT, "_boot_err.log"), "w", encoding="utf-8") as ferr:
    boot = subprocess.Popen(
        [JAVA, "-Dfile.encoding=UTF-8", "-jar", JAR],
        cwd=r"d:\代码项目\毕业设计\music-recommendation",
        stdout=fout, stderr=ferr,
    )

ready = False
for i in range(120):
    time.sleep(1)
    if boot.poll() is not None: print("启动失败"); sys.exit(1)
    try: urllib.request.urlopen(BASE + "/", timeout=2); ready = True; print(f"[+] 启动就绪 {i+1}s"); break
    except urllib.error.HTTPError: ready = True; print(f"[+] 启动就绪 {i+1}s"); break
    except: pass

# ---- Python urllib 完整登录 ----
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

# 1. GET /login 建 session
resp = opener.open(BASE + "/login")
html = resp.read().decode("utf-8", "ignore")
csrf = re.search(r'name="_csrf"\s+value="([^"]+)"', html)
csrf = csrf.group(1) if csrf else ""

# 2. GET /captcha 存验证码到 session
opener.open(BASE + "/captcha").read()

# 3. POST /doLogin
data = urllib.parse.urlencode({
    "username": "admin", "password": "admin123",
    "captcha": "ab", "_csrf": csrf,
}).encode()
req = urllib.request.Request(BASE + "/doLogin", data=data, method="POST",
                             headers={"Content-Type": "application/x-www-form-urlencoded"})
try:
    resp = opener.open(req)
    final = resp.geturl()
except urllib.error.HTTPError as e:
    final = e.geturl()

print(f"[+] 登录后 URL = {final}")
print(f"[+] cookies:")
for c in cj:
    print(f"    name={c.name} value={c.value} domain={c.domain} path={c.path}")

# 验证一下登录后能否访问受保护页
try:
    r = opener.open(BASE + "/admin", timeout=5)
    print(f"[+] urllib 直接访问 /admin -> HTTP {r.status}")
except urllib.error.HTTPError as e:
    print(f"[X] urllib 访问 /admin -> HTTP {e.code} ({e.geturl()})")

# ---- Playwright ----
from playwright.sync_api import sync_playwright, Page

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})

    # 用完整 cookie 属性 — domain 强制为 localhost
    pw_cookies = []
    for c in cj:
        cookie = {
            "name": c.name,
            "value": c.value,
            "domain": "localhost",
            "path": c.path or "/",
        }
        # 加 secure 属性如果需要
        if c.secure:
            cookie["secure"] = True
        pw_cookies.append(cookie)
    print(f"[+] Playwright cookies: {pw_cookies}")
    ctx.add_cookies(pw_cookies)

    page = ctx.new_page()

    def snap(url_path, name):
        url = BASE + url_path if url_path.startswith("/") else url_path
        print(f"[snap] {name} <- {url}")
        page.goto(url, wait_until="domcontentloaded", timeout=15000)
        page.wait_for_timeout(2000)
        cur_url = page.url
        title = page.title()
        print(f"       URL={cur_url}  title={title}")
        h = page.evaluate("() => Math.max(document.documentElement.scrollHeight, document.body.scrollHeight, 900)")
        page.set_viewport_size({"width": 1440, "height": int(h)})
        page.wait_for_timeout(300)
        fp = os.path.join(OUT, f"{name}.png")
        page.screenshot(path=fp, full_page=True)
        print(f"       -> {name}.png ({os.path.getsize(fp)/1024:.0f} KB)")

    snap("/", "home")
    snap("/song/1", "songs")
    snap("/playlist/mine", "playlists")
    snap("/admin", "admin")

    browser.close()

boot.terminate()
try: boot.wait(timeout=5)
except: boot.kill()

print("\n===== Final =====")
for f in sorted(os.listdir(OUT)):
    if f.endswith(".png"):
        fp = os.path.join(OUT, f)
        print(f"  {f}  {os.path.getsize(fp)/1024:.0f} KB  {fp}")
