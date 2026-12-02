"""截一张 HTML 页面：python3 shot.py page.html out.png W H"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from render import _chrome
from playwright.sync_api import sync_playwright
page_path, out, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=_chrome(), args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": w, "height": h})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + os.path.abspath(page_path))
    pg.wait_for_function("window.READY === true", timeout=20000)
    pg.evaluate("document.fonts.ready")
    pg.screenshot(path=out)
    print(out, errs)
    b.close()
