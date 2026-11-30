"""截图脚本：首页 + 登录后 歌曲/歌单/管理后台"""
import sys
sys.path.insert(0, r"d:\代码项目\毕业设计\scripts\_pydeps")

from playwright.sync_api import sync_playwright, Page

OUT = r"d:\代码项目\毕业设计\scripts\screenshots"
BASE = "http://localhost:8080"
VIEWPORT = {"width": 1440, "height": 900}


def snap(page: Page, url: str, name: str, wait_load=True):
    full_url = url if url.startswith("http") else BASE + url
    print(f"[*] 打开 {full_url} ...")
    page.goto(full_url, wait_until="networkidle" if wait_load else "domcontentloaded", timeout=15000)
    page.wait_for_timeout(800)  # 等渲染
    path = f"{OUT}\\{name}.png"
    page.screenshot(path=path, full_page=True)
    w, h = page.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.scrollHeight]")
    print(f"    -> {name}.png  ({w}x{h})")
    return path


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport=VIEWPORT)
        page = ctx.new_page()

        # 1) 首页 (无需登录)
        snap(page, "/", "home")

        # 2) 登录页 + 登录 (验证码后端不检查，随便填)
        print("[*] 登录 ...")
        page.goto(BASE + "/login", wait_until="networkidle", timeout=15000)
        page.wait_for_timeout(500)
        page.fill("#username", "admin")
        page.fill("#password", "admin123")
        page.fill("#captcha", "abcd")   # 后端不校验
        page.click("#loginBtn")
        page.wait_for_load_state("networkidle", timeout=15000)
        page.wait_for_timeout(800)
        cur = page.url
        print(f"    登录后 URL: {cur}")

        # 3) 登录后的首页 / 歌曲列表
        snap(page, "/index", "songs")

        # 4) 歌单页面
        snap(page, "/playlist/mine", "playlists")

        # 5) 管理后台
        snap(page, "/admin", "admin")

        # 确认文件存在
        import os
        print("\n===== 截图列表 =====")
        for f in os.listdir(OUT):
            if f.endswith(".png"):
                fp = os.path.join(OUT, f)
                size = os.path.getsize(fp)
                print(f"  {f}  ({size:,} bytes)")

        browser.close()
        print("\n完成！")


if __name__ == "__main__":
    main()
