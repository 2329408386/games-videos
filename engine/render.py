"""用 headless Chromium 逐帧截图 scene.html（window.seek(t) 驱动），管道送给 ffmpeg 编码。"""
import json
import os
import subprocess
import sys
import time

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SIZES = {"landscape": (1920, 1080), "portrait": (1080, 1920)}


def _chrome():
    """优先用 playwright 自己的浏览器；版本不匹配时回退到本机已装的 headless shell。"""
    import glob
    for pat in ["~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell",
                "~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome"]:
        hits = sorted(glob.glob(os.path.expanduser(pat)))
        if hits:
            return hits[-1]
    return None


def _open(p, lesson_dir, timing, aspect, html=None):
    w, h = SIZES[aspect]
    browser = p.chromium.launch(executable_path=_chrome(), args=["--disable-web-security", "--allow-file-access-from-files",
                                      "--font-render-hinting=none", "--disable-gpu-vsync"])
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    page.add_init_script("window.TIMING = " + json.dumps(timing, ensure_ascii=False) + ";")
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: m.type == "error" and errors.append(m.text))
    url = "file://" + (html or os.path.join(lesson_dir, "scene.html")) + f"?aspect={aspect}"
    page.goto(url)
    page.wait_for_function("window.SCENE_READY === true", timeout=60000)
    page.evaluate("document.fonts.ready")
    if errors:
        print("  页面错误:", errors[:5])
    return browser, page, errors


def stills(lesson_dir, timing, aspect, ts):
    out_dir = os.path.join(lesson_dir, ".cache", "stills")
    os.makedirs(out_dir, exist_ok=True)
    with sync_playwright() as p:
        browser, page, errors = _open(p, lesson_dir, timing, aspect)
        for t in ts:
            page.evaluate("t => window.seek(t)", t)
            path = os.path.join(out_dir, f"{aspect}_{t:07.2f}.png")
            page.screenshot(path=path)
            print("  ", path)
        if errors:
            print("  页面错误:", errors[:10])
        browser.close()


def render_video(lesson_dir, timing, aspect, out_path, wav, fps=30, rng=None):
    w, h = SIZES[aspect]
    total = timing["duration"]
    t0, t1 = (rng if rng else (0, total))
    n = int((t1 - t0) * fps)
    tmp = out_path + ".video.mp4"
    cmd = [FFMPEG, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps),
           "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-r", str(fps), tmp]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    start = time.time()
    with sync_playwright() as p:
        browser, page, errors = _open(p, lesson_dir, timing, aspect)
        for i in range(n):
            t = t0 + i / fps
            page.evaluate("t => window.seek(t)", t)
            enc.stdin.write(page.screenshot(type="jpeg", quality=93))
            if i % (fps * 5) == 0:
                el = time.time() - start
                eta = el / max(i, 1) * (n - i)
                print(f"\r  帧 {i}/{n}  已用 {el:.0f}s  剩余约 {eta:.0f}s", end="", flush=True)
        browser.close()
    enc.stdin.close()
    enc.wait()
    print(f"\r  画面完成 {n} 帧，用时 {time.time() - start:.0f}s" + " " * 20)
    if wav:
        cmd = [FFMPEG, "-y", "-loglevel", "error", "-i", tmp]
        if rng:
            cmd += ["-ss", str(t0), "-t", str(t1 - t0)]
        cmd += ["-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", out_path]
        subprocess.run(cmd, check=True)
        os.remove(tmp)
    else:
        os.replace(tmp, out_path)
    print("  ✔", out_path)


if __name__ == "__main__":
    print("请通过 build.py 调用", file=sys.stderr)
