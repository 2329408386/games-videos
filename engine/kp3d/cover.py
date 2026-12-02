"""知识点 3D 视频封面：片头镜头的首帧图（两位主持人 + 本课场景）+ 大标题 + 本集要点词。

  python3 engine/kp3d/cover.py <知识点目录> --ep 1     出一集封面
  python3 engine/kp3d/cover.py --all                   给 output/知识点 下所有已出片的 3D 视频补封面

输出：视频同目录的 <视频名>_封面.png（1080×1920，标题在 3:4 安全区内），并把它嵌进 mp4 当缩略图（不重新编码）。
ep 配置里可写 "cover_shot": "<镜头id>" 换背景镜头，"cover_keys": [...] 指定要点词。
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_kp3d as B  # noqa: E402


def keys_of(cfg, n=4):
    """本集要点：大字词、形近字对，取前 n 个（太长的不要）。"""
    if cfg.get("cover_keys") is not None:
        return cfg["cover_keys"]
    out = []
    for sh in cfg["shots"]:
        c = sh.get("card") or {}
        k = None
        if c.get("pair"):
            k = "".join(ch for ch, _ in c["pair"])
        elif c.get("big") and len(c["big"]) <= 5:
            k = c["big"]
        if k and k not in out:
            out.append(k)
    return out[:n] if len(out) >= 2 else []


def name_lines(cfg):
    name = cfg["lesson_title"]
    if cfg.get("title_tag"):
        return [name]
    parts = [p for p in re.split(r"[，,]", name) if p]
    if len(parts) == 2:
        return ["《" + parts[0] + "，", parts[1] + "》"]
    return ["《" + name + "》"]


def make_cover(kdir, ep, video):
    cfg = B.load(kdir, ep)
    sid = cfg.get("cover_shot") or next((s["id"] for s in cfg["shots"] if s.get("title")), cfg["shots"][0]["id"])
    sh = next(s for s in cfg["shots"] if s["id"] == sid)
    gdir = os.path.join(kdir, ".cache", "kp3d", "gen")
    img, _ = B.agnes.image(sh["image_prompt"], gdir, tag=sh["id"], extra={"image": B.CAST["ref_url"]})  # 已缓存，直接取
    data = {"bg": "file://" + os.path.abspath(img),
            "vol": cfg.get("title_tag") or f"{cfg['volume']} · 第{cfg.get('lesson_no')}课",
            "name": name_lines(cfg), "ep": cfg["ep_title"], "keys": keys_of(cfg)}
    png = video[:-4] + "_封面.png"
    from playwright.sync_api import sync_playwright
    from render import _chrome
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=_chrome(), args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": B.W, "height": B.H})
        pg.goto("file://" + os.path.join(HERE, "cover.html"))
        pg.wait_for_function("window.READY === true")
        pg.evaluate("d => window.draw(d)", data)
        pg.wait_for_timeout(100)
        pg.screenshot(path=png)
        b.close()
    if os.path.exists(video):  # 嵌进 mp4 当缩略图（流复制，不改画面）
        tmp = video[:-4] + ".cover_tmp.mp4"
        subprocess.run([B.FFMPEG, "-v", "error", "-y", "-i", video, "-i", png, "-map", "0:v:0", "-map", "0:a?",
                        "-map", "1", "-c", "copy", "-c:v:1", "mjpeg", "-q:v:1", "3",
                        "-disposition:v:1", "attached_pic", "-movflags", "+faststart", tmp], check=True)
        shutil.move(tmp, video)
    return png


def find_all():
    out = []
    for v in sorted(glob.glob(os.path.join(B.ROOT, "output", "知识点", "**", "*_3D竖屏.mp4"), recursive=True)):
        rel = os.path.relpath(os.path.dirname(v), os.path.join(B.ROOT, "output", "知识点"))
        m = re.match(r"(.+)_(\d+).+_3D竖屏\.mp4$", os.path.basename(v))
        kdir = os.path.join(B.ROOT, "knowledge", rel, m.group(1))
        if os.path.exists(os.path.join(kdir, f"ep{m.group(2)}_3d.json")):
            out.append((kdir, int(m.group(2)), v))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kdir", nargs="?")
    ap.add_argument("--ep", type=int, default=1)
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    if a.all:
        for kdir, ep, v in find_all():
            print("  ✔", make_cover(kdir, ep, v), flush=True)
        return
    kdir = os.path.abspath(a.kdir)
    hits = [v for k, e, v in find_all() if k == kdir and e == a.ep]
    print("  ✔", make_cover(kdir, a.ep, hits[0] if hits else os.path.join(kdir, f"ep{a.ep}_cover.mp4")))


if __name__ == "__main__":
    main()
