"""知识点视频出片（竖屏 1080×1920）：主持人小柚 + 墨点儿（SVG，固定形象）叠在本课 AI 实拍镜头（虚化）上。

用法：
  python3 engine/kp/build_kp.py <知识点目录> --ep 1                 全流程 → output/知识点/...mp4
  python3 engine/kp/build_kp.py <知识点目录> --ep 1 --timing        只合成配音、排时间轴，报告时长
  python3 engine/kp/build_kp.py <知识点目录> --ep 1 --stills 3,20,45  关键帧（合成背景）+ 联系表
  python3 engine/kp/build_kp.py --cast-sheet                          角色设定图

<知识点目录> 例：knowledge/语文/三年级上册/16-富饶的西沙群岛，里面有 source.md（知识点原文）和 ep1.json、ep2.json。
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(HERE)
ROOT = os.path.dirname(ENGINE)
sys.path.insert(0, ENGINE)
sys.path.insert(0, HERE)
import audio  # noqa: E402
import tts  # noqa: E402
import check_kp  # noqa: E402
from render import _open  # noqa: E402
import imageio_ffmpeg  # noqa: E402

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 1080, 1920, 30
XF = 0.6
MAX_DUR = 180.0
BIG = "/root/data/disk/gv-build/知识点"

# 固定主持人音色
VOICES = {
    "柚": ("zh-CN-XiaoyiNeural", "+0%", "+0Hz"),
    "墨": ("zh-CN-YunxiaNeural", "+6%", "+18Hz"),
}
NAMES = {"柚": "小柚", "墨": "墨点儿"}


def ff(args):
    r = subprocess.run([FFMPEG, "-y", "-loglevel", "error", *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("ffmpeg 失败: " + r.stderr[-1500:])


def probe_dur(path):
    r = subprocess.run([FFMPEG, "-i", path], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


ANNOT = re.compile(r"（([a-zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜü]+)）")


def parse_sentence(s):
    """去掉（pinyin）注音，返回 (纯文本, [(字下标, 拼音)])。"""
    plain, marks, pos = "", [], 0
    for m in ANNOT.finditer(s):
        plain += s[pos:m.start()]
        marks.append((len(plain) - 1, m.group(1)))
        pos = m.end()
    plain += s[pos:]
    return plain, marks


def parse_reads(s):
    return [{"py": a, "word": b} for a, b in re.findall(r"(\S+?)（(.+?)）", s.replace("、", " "))]


def expand(beat):
    """把 {"read": "0-9"} / {"sentence": 0} 这类简写展开成普通台词步骤。"""
    out = []
    items = beat.get("items", [])
    for st in beat["steps"]:
        if "read" in st:
            a, b = map(int, st["read"].split("-"))
            for k in range(a, b + 1):
                it = items[k]
                word = it[0] if isinstance(it, list) else it
                fmt = st.get("fmt")
                text = fmt.format(*it) if fmt else word
                out.append({"who": st.get("who", "柚"), "text": text, "cue": [f"c{k}={word}"], "cap": False,
                            "gap": st.get("gap", beat.get("read_gap", 0.5)), "page": k})
        elif "sentence" in st:
            it = items[st["sentence"]]
            plain, _ = parse_sentence(it["sentence"])
            out.append(dict(st, text=plain, cap=False))
        else:
            out.append(dict(st))
    return out


def prepare(kdir, ep):
    cfg = json.load(open(os.path.join(kdir, f"ep{ep}.json"), encoding="utf-8"))
    for b in cfg["beats"]:
        if b["type"] == "polyphone":
            for it in b["items"]:
                it["plain"], it["marks"] = parse_sentence(it["sentence"])
                it["readings"] = parse_reads(it["reads"])
        b["steps"] = expand(b)
    return cfg


def map_times(display, say, say_times, dur):
    """台词显示文字与送 TTS 的文字不同时，按比例把逐字时刻映射到显示文字上。"""
    if display == say:
        return say_times
    n = max(len(display), 1)
    return [round(dur * 0.92 * k / n, 3) for k in range(len(display))]


def find_cue(text, chars, word, from_pos):
    i = text.find(word, from_pos)
    if i < 0:
        i = text.find(word)
    if i < 0:
        raise ValueError(f"提示词“{word}”不在台词里：{text}")
    return chars[i], i + len(word)


def build_timing(kdir, ep, cfg):
    cache = os.path.join(kdir, ".cache", "tts")
    rep = cfg.get("tts_replace", {})
    t = 0.5
    voices, sfx = [], []
    for bi, b in enumerate(cfg["beats"]):
        b["start"] = round(t, 3)
        if b["type"] not in ("intro",):
            sfx.append((t + 0.05, "whoosh", 0.5, 0.0))
        t += 0.9 if b.get("title") else 0.3
        cues, anon = {}, 0
        for st in b["steps"]:
            st["start"] = round(t, 3)
            if "wait" in st:
                st["end"] = round(t + st["wait"], 3)
                if "countdown" in st:
                    for k in range(int(st["wait"])):
                        sfx.append((t + k, "tick", 0.8, 0.0))
                t = st["end"] + 0.15
                continue
            voice, rate, pitch = VOICES[st["who"]]
            say = st.get("say", st["text"])
            for a, bb in rep.items():
                say = say.replace(a, bb)
            r = tts.synth(say, voice, st.get("rate", rate), pitch, cache)
            # edge-tts 末尾约 1s 静音：按最后一个词的结束时刻算有效时长
            dur = min(r["duration"], max((w["end"] for w in r["words"]), default=r["duration"]) + 0.2)
            rel = map_times(st["text"], say, r["chars"], dur)
            st["chars"] = [round(t + x, 3) for x in rel]
            st["end"] = round(t + dur, 3)
            voices.append((t, r["wav"]))
            pos = 0
            for c in st.get("cue", []):
                name, word = c.split("=", 1) if "=" in c else (f"c{anon}", c)
                if "=" not in c:
                    anon += 1
                src = say if word in say else st["text"]
                tm = r["chars"] if src == say else rel
                ct, pos = find_cue(src, tm, word, pos if src == say else 0)
                cues[name] = round(t + ct, 3)
                st.setdefault("cue_times", {})[name] = cues[name]
                kind = name[0]
                if kind == "a":
                    sfx.append((t + ct, "ding", 0.9, 0.0))
                elif kind in "crm":
                    sfx.append((t + ct, "pop", 0.55, 0.0))
            if st.get("oops"):
                sfx.append((st["end"] + 0.05, "boing", 0.8, 0.0))
            t = st["end"] + st.get("gap", 0.35)
        b["cues"] = cues
        b["end"] = round(t + 0.35, 3)
        t = b["end"] + 0.1
    total = round(t + 0.6, 3)
    timing = {"duration": total, "meta": {k: cfg.get(k) for k in ("lesson_title", "lesson_no", "volume", "ep", "ep_title")},
              "beats": cfg["beats"], "names": NAMES}
    return timing, voices, sfx


def latest_clip(lesson_dir, sid):
    hits = [p for p in glob.glob(os.path.join(ROOT, lesson_dir, ".cache", "gen", sid + "_*.mp4")) if not p.endswith(".part")]
    if not hits:
        raise FileNotFoundError(f"课文镜头没生成：{sid}")
    return max(hits, key=os.path.getmtime)


def build_bg(cfg, timing, work):
    """背景轨：按 beat 切分课文 AI 镜头，缩小-模糊-放大 + 压暗，交叉淡化拼接。"""
    segs = []
    for b in timing["beats"]:
        ids = b.get("bg") or ["01_title"]
        span = b["end"] - b["start"] + (0.1 if b is not timing["beats"][-1] else timing["duration"] - b["end"])
        for k, sid in enumerate(ids):
            segs.append((sid, span / len(ids)))
    # 第一个镜头从 0 开始（beat 从 0.5 开始，把开头余量并进去）
    segs[0] = (segs[0][0], segs[0][1] + timing["beats"][0]["start"])
    tot = sum(d for _, d in segs)
    segs[-1] = (segs[-1][0], segs[-1][1] + timing["duration"] - tot)
    paths, durs = [], []
    for i, (sid, d) in enumerate(segs):
        src = latest_clip(cfg["lesson"], sid)
        out = os.path.join(work, f"bg_{i:02d}_{sid}.mp4")
        L = d + XF
        sd = probe_dur(src)
        slow = min(1.0 / 0.74, max(1.0, L / max(sd - 0.2, 0.1)))
        vf = (f"setpts={slow:.4f}*PTS,scale=270:480:force_original_aspect_ratio=increase,crop=270:480,"
              f"gblur=sigma=3.5,scale={W}:{H}:flags=bicubic,eq=brightness=-0.06:saturation=1.15,"
              f"fps={FPS},trim=duration={L:.3f},setpts=PTS-STARTPTS")
        ff(["-stream_loop", "-1", "-i", src, "-vf", vf, "-an", "-t", f"{L:.3f}", "-c:v", "libx264",
            "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out])
        paths.append(out)
        durs.append(d)
    # 每组 ≤6 路交叉淡化，再把组拼起来（避免内存峰值）
    groups, gdurs = [], []
    for g0 in range(0, len(paths), 6):
        ps, ds = paths[g0:g0 + 6], durs[g0:g0 + 6]
        out = os.path.join(work, f"bgg_{g0:02d}.mp4")
        xfade(ps, ds, out)
        groups.append(out)
        gdurs.append(sum(ds))
    final = os.path.join(work, "bg.mp4")
    if len(groups) == 1:
        os.replace(groups[0], final)
    else:
        xfade(groups, gdurs, final)
    return final


def xfade(paths, durs, out):
    if len(paths) == 1:
        ff(["-i", paths[0], "-c", "copy", out])
        return
    inputs, fc, cur, acc = [], [], "[0:v]", 0.0
    for p in paths:
        inputs += ["-i", p]
    for i in range(1, len(paths)):
        acc += durs[i - 1]
        fc.append(f"{cur}[{i}:v]xfade=transition=fade:duration={XF}:offset={acc:.3f}[x{i}]")
        cur = f"[x{i}]"
    ff([*inputs, "-filter_complex", ";".join(fc), "-map", cur, "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "18", "-pix_fmt", "yuv420p", out])


def work_dir(kdir, ep):
    link = os.path.join(kdir, ".cache", "kp_build")
    if not os.path.exists(link):
        tgt = os.path.join(BIG, os.path.relpath(os.path.abspath(kdir), os.path.join(ROOT, "knowledge")))
        os.makedirs(tgt, exist_ok=True)
        os.makedirs(os.path.dirname(link), exist_ok=True)
        os.symlink(tgt, link)
    d = os.path.join(link, f"ep{ep}")
    os.makedirs(d, exist_ok=True)
    return d


STAGE = os.path.join(HERE, "stage.html")


def stills(timing, bg, ts, work):
    from PIL import Image
    from playwright.sync_api import sync_playwright
    outs = []
    with sync_playwright() as p:
        browser, page, errors = _open(p, work, timing, "portrait", html=STAGE)
        for t in ts:
            page.evaluate("t => window.seek(t)", t)
            fg = os.path.join(work, f"fg_{t:07.2f}.png")
            page.screenshot(path=fg, omit_background=True)
            bgf = os.path.join(work, f"bgf_{t:07.2f}.png")
            ff(["-ss", f"{t:.3f}", "-i", bg, "-frames:v", "1", bgf])
            im = Image.open(bgf).convert("RGBA")
            im.alpha_composite(Image.open(fg).convert("RGBA"))
            out = os.path.join(work, f"still_{t:07.2f}.png")
            im.convert("RGB").save(out)
            outs.append(out)
        if errors:
            print("  页面错误:", errors[:10])
        browser.close()
    sheet = os.path.join(work, "stills_sheet.png")
    subprocess.run([sys.executable, os.path.join(ENGINE, "contact.py"), sheet, *outs, "--cols", "4", "--w", "480"], check=True)
    return sheet


def render(timing, bg, wav, out_path, t0=0.0):
    """t0>0：只渲染 t0 之后的画面，前面复用已有成片（画面没变的部分），音频用新混音。"""
    from playwright.sync_api import sync_playwright
    f0 = int(round(t0 * FPS))
    t0 = f0 / FPS
    n = int(timing["duration"] * FPS) - f0
    tmp = out_path + ".part.mp4"
    if f0:
        prev = out_path + ".prev.mp4"
        if not os.path.exists(prev):
            os.replace(out_path, prev)
        cmd = [FFMPEG, "-y", "-loglevel", "error", "-ss", f"{t0:.3f}", "-i", bg, "-f", "image2pipe", "-framerate", str(FPS),
               "-c:v", "png", "-i", "-", "-filter_complex", "[0:v][1:v]overlay=format=auto:shortest=1,format=yuv420p[v]",
               "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-r", str(FPS), tmp]
    else:
        cmd = [FFMPEG, "-y", "-loglevel", "error", "-i", bg, "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "png",
           "-i", "-", "-i", wav, "-filter_complex", "[0:v][1:v]overlay=format=auto:shortest=1,format=yuv420p[v]",
           "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    start = time.time()
    with sync_playwright() as p:
        browser, page, errors = _open(p, os.path.dirname(out_path), timing, "portrait", html=STAGE)
        for i in range(n):
            page.evaluate("t => window.seek(t)", (f0 + i) / FPS)
            enc.stdin.write(page.screenshot(type="png", omit_background=True))
            if i % (FPS * 5) == 0:
                el = time.time() - start
                print(f"\r  帧 {i}/{n}  已用 {el:.0f}s  剩余约 {el / max(i, 1) * (n - i):.0f}s", end="", flush=True)
        if errors:
            print("\n  页面错误:", errors[:10])
        browser.close()
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError("ffmpeg 编码失败")
    if f0:
        prev = out_path + ".prev.mp4"
        ff(["-i", prev, "-i", tmp, "-i", wav, "-filter_complex",
            f"[0:v]trim=end_frame={f0},setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]",
            "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path + ".join.mp4"])
        os.replace(out_path + ".join.mp4", out_path)
        os.remove(tmp)
        os.remove(prev)
        return print(f"\n  ✔ {out_path}  {probe_dur(out_path):.1f}s（{t0:.1f}s 之前复用旧画面）")
    os.replace(tmp, out_path)
    print(f"\n  ✔ {out_path}  {probe_dur(out_path):.1f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kdir", nargs="?")
    ap.add_argument("--ep", type=int, default=1)
    ap.add_argument("--timing", action="store_true", help="只排时间轴")
    ap.add_argument("--stills", default="", help="逗号分隔的时刻；all = 每个 beat 中点")
    ap.add_argument("--cast-sheet", action="store_true")
    ap.add_argument("--from", dest="t_from", type=float, default=0.0,
                    help="只重渲这个时刻之后的画面（前面的台词/画面必须没变），前面复用已有成片")
    a = ap.parse_args()
    if a.cast_sheet:
        out = os.path.join(ROOT, "output", "知识点", "角色设定_小柚_墨点儿.png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run([sys.executable, os.path.join(HERE, "shot.py"), os.path.join(HERE, "cast_sheet.html"), out, "1800", "1300"], check=True)
        return
    kdir = os.path.abspath(a.kdir)
    cfg = prepare(kdir, a.ep)
    check_kp.check(kdir, cfg)
    timing, voices, sfx = build_timing(kdir, a.ep, cfg)
    work = work_dir(kdir, a.ep)
    json.dump(timing, open(os.path.join(work, "timing.json"), "w"), ensure_ascii=False, indent=1)
    print(f"  时长 {timing['duration']:.1f}s")
    for b in timing["beats"]:
        print(f"    {b['start']:6.1f}–{b['end']:6.1f}  {b['end'] - b['start']:5.1f}s  {b['type']}  {b.get('title', '')}")
    if timing["duration"] > MAX_DUR:
        print(f"  ! 超过 {MAX_DUR:.0f}s 上限，请精简台词或改成只上屏")
    if a.timing:
        return
    bg = os.path.join(work, "bg.mp4")
    sig = json.dumps([(b["start"], b["end"], b.get("bg")) for b in timing["beats"]] + [timing["duration"]])
    sigf = bg + ".sig"
    if not (os.path.exists(bg) and os.path.exists(sigf) and open(sigf).read() == sig):
        print("  背景轨 …")
        build_bg(cfg, timing, work)
        open(sigf, "w").write(sig)
    if a.stills:
        if a.stills == "all":
            ts = []
            for b in timing["beats"]:
                ts += [b["start"] + (b["end"] - b["start"]) * f for f in (0.3, 0.75)]
        else:
            ts = [float(x) for x in a.stills.split(",")]
        print("  ✔", stills(timing, bg, ts, work))
        return
    stereo = audio.mix(timing["duration"], voices, sfx, cfg.get("bgm_volume", 0.32), cfg.get("bgm", "playful"))
    wav = os.path.join(work, "mix.wav")
    audio.write_wav(wav, stereo)
    rel = os.path.relpath(os.path.dirname(kdir), os.path.join(ROOT, "knowledge"))
    name = os.path.basename(kdir)
    out = os.path.join(ROOT, "output", "知识点", rel, f"{name}_{a.ep}{cfg['ep_title']}_竖屏.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if a.t_from and not os.path.exists(out):
        raise SystemExit("--from 需要已有成片")
    render(timing, bg, wav, out, a.t_from)


if __name__ == "__main__":
    main()
