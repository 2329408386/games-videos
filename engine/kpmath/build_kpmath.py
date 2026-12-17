"""数学知识点短视频：3D 情境（柚柚/墨点儿，Agnes 生成）+ 程序化精确动画演示（math.js，逐字对准台词）。

配音和语文知识点（kp3d）一样：**由视频模型原生生成**（提示词写“柚柚用小女孩声音说：‘…’”，有真实语气、口型对得上）。
- 3d 镜头：整屏播放配音镜头。
- anim 镜头：动画是主画面，每段台词配一个“配音镜头”（两人坐在教室书桌后对着镜头说），以画中画小窗放在底部。
台词按 ≤38 字分组，每组一个配音镜头（视频最长 12 秒）；faster-whisper 对齐出逐字时刻（engine/align_asr.py），
动画步骤照常卡在关键词上；镜头按说话区间裁切后首尾相接，吻合度 < 0.75 提示重做。
（2026-12-07 用户试过 edge / 千问 TTS 都嫌不自然，改用此方案。）

用法：
  python3 engine/kpmath/build_kpmath.py <知识点目录> --ep 1 --stills    动画关键帧联系表（配音镜头没生成时按字数估算时长）
  python3 engine/kpmath/build_kpmath.py <知识点目录> --ep 1 --images    配音镜头首帧图联系表
  python3 engine/kpmath/build_kpmath.py <知识点目录> --ep 1 --gen-only  生成配音镜头 + 对齐打分
  python3 engine/kpmath/build_kpmath.py <知识点目录> --ep 1             全流程出片
  --regen id1,id2 重做首帧图+视频；--regen-video id 只重做视频（id 形如 03_half_v1）

脚本 epN_math.json：
  volume / lesson_title / ep_title / title_tag / header / bgm / bgm_volume / pip_scene（画中画镜头场景，可选）
  beats[]: {id, type:"3d"|"anim", lines:[[柚|墨, 台词, {ctx:语气}?], …], say:{行号: 送视频模型的同音字版本},
            groups:[[行号…]…]（可选，手动分组）, hold_after(第几行后定格倒计时), hold(秒), tail
            3d: scene(首帧图), action(动作), title:true(片头卡)
            anim: objs[], steps[{at:[行号,"词",第几次] | at:秒, delay, do, obj, …, sfx}]}
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(HERE)
ROOT = os.path.dirname(ENGINE)
sys.path.insert(0, ENGINE)
sys.path.insert(0, os.path.join(ENGINE, "kp3d"))
import agnes  # noqa: E402,F401
import audio  # noqa: E402
import build_ai  # noqa: E402
import tts  # noqa: E402
import build_kp3d as K  # noqa: E402
from build_ai import ff, probe_dur, FFMPEG  # noqa: E402

W, H, FPS = 1080, 1920, 30
MAXN = 38                                   # 每个配音镜头最多字数（不计标点）
PIP = {"x": 300, "y": 1215, "w": 480, "h": 340}
PIP_CROP_Y = 0.50                           # 画中画取 720x1260 原片里以此高度比例为中心的一条
PIP_SCENE = ("The two characters sit side by side behind a small wooden desk in a bright cozy classroom, a plain green "
             "chalkboard with nothing written on it behind them, medium shot, both faces fully visible in the middle of "
             "the frame, looking at the camera, friendly")
PIP_ACTION = "The two friends talk to the camera like little teachers, with small natural head movements and hand gestures."


def npunct(s):
    return len(K.PUNCT.sub("", s))


# ---------------- 脚本 → 配音镜头 ----------------
def load(kdir, ep):
    cfg = json.load(open(os.path.join(kdir, f"ep{ep}_math.json"), encoding="utf-8"))
    C = K.CAST
    for b in cfg["beats"]:
        b["spoken"] = [b.get("say", {}).get(str(i), ln[1]) for i, ln in enumerate(b["lines"])]
        b["clips"] = []
        for k, g in enumerate(b.get("groups") or auto_groups(b)):
            scene = b["scene"] if b["type"] == "3d" else cfg.get("pip_scene", PIP_SCENE)
            action = b["action"] if b["type"] == "3d" else PIP_ACTION
            parts = []
            for j, i in enumerate(g):
                who, ctx = b["lines"][i][0], (b["lines"][i][2] if len(b["lines"][i]) > 2 else {}).get("ctx")
                v = C["voices"][who]
                head = ("Then " + v) if j else (v[0].upper() + v[1:])
                parts.append(f"{head} says in Mandarin Chinese{f' ({ctx})' if ctx else ''}: “{b['spoken'][i]}”")
            n = sum(npunct(b["spoken"][i]) for i in g)
            b["clips"].append({
                "id": f"{b['id']}_v{k}", "lines": g, "text": "".join(b["spoken"][i] for i in g),
                "clip": int(min(12, max(5, round(n / 4.2 + 2.0)))),
                "image_prompt": f"{C['style']}. The same two characters from the reference image: {C['cast']}. "
                                f"{scene}. One single scene, not a collage.",
                "video_prompt": f"{action} {' '.join(parts)} Natural lip sync, lively expressive acting, the characters keep "
                                f"exactly the same look. 3D animated feature film style, smooth gentle camera. Audio: only "
                                f"these Mandarin Chinese lines spoken clearly by the characters plus soft natural ambient "
                                f"sound; no music, no other speech, no narration."})
    return cfg


def auto_groups(b):
    gs, cur, n = [], [], 0
    for i, s in enumerate(b["spoken"]):
        m = npunct(s)
        if cur and n + m > MAXN:
            gs.append(cur)
            cur, n = [], 0
        cur.append(i)
        n += m
        if b.get("hold_after") == i:
            gs.append(cur)
            cur, n = [], 0
    if cur:
        gs.append(cur)
    return gs


def all_clips(cfg):
    return [c for b in cfg["beats"] for c in b["clips"]]


# ---------------- 对齐 + 时间轴 ----------------
def align(c):
    """配音镜头逐字时刻（缓存）；没视频时按 4.2 字/秒估算。"""
    if not c.get("video"):
        t, out = 0.6, []
        for i, ch in enumerate(c["text"]):
            if not K.PUNCT.match(ch):
                out.append({"i": i, "start": t, "end": t + 0.24})
                t += 0.24
            elif ch in "，。！？；：":
                t += 0.25
        c["words"], c["score"], c["vdur"] = out, None, t + 0.8
        return
    cache = c["video"] + ".align.json"
    st = os.stat(c["video"])  # 重做后视频同名覆盖：键里带大小和修改时间，否则沿用旧视频的时间戳（2026-12-07 修）
    key = hashlib.md5(f'{c["text"]}|{st.st_size}|{int(st.st_mtime)}'.encode()).hexdigest()[:10]
    if os.path.exists(cache) and json.load(open(cache)).get("key") == key:
        c["words"] = json.load(open(cache))["words"]
    else:
        c["words"] = tts._align_asr(c["text"], c["video"])
        json.dump({"key": key, "words": c["words"]}, open(cache, "w"), ensure_ascii=False)
    c["score"] = round(len(c["words"]) / max(1, npunct(c["text"])), 2)
    c["vdur"] = probe_dur(c["video"])


def timeline(cfg):
    t0 = 0.0
    for b in cfg["beats"]:
        b["t0"], b["L"], t = t0, [None] * len(b["lines"]), 0.0
        for c in b["clips"]:
            align(c)
            ws = c["words"]
            if not ws:
                raise SystemExit(f"{c['id']} 一个字都没对上，配音镜头需要重做（--regen-video {c['id']}）")
            a = max(0.0, ws[0]["start"] - (0.5 if b["type"] == "3d" else 0.3))
            z = min(c["vdur"], max(w["end"] for w in ws) + 0.5)
            c["a"], c["z"], c["off"] = round(a, 3), round(z, 3), round(t, 3)
            pos = 0
            for i in c["lines"]:
                sp = b["spoken"][i]
                mine = [w for w in ws if pos <= w["i"] < pos + len(sp)]
                prev = b["L"][i - 1]["end"] if i and b["L"][i - 1] else t
                if mine:
                    st, en = t + mine[0]["start"] - a, t + max(w["end"] for w in mine) - a
                else:  # 这句没对上：放在上一句后面，字时刻均分
                    st, en = prev + 0.2, prev + 0.2 + 0.24 * npunct(sp)
                chars, last, m = [], 0.0, {w["i"] - pos: w["start"] for w in mine}
                for k in range(len(sp)):
                    last = (t + m[k] - a - st) if k in m else (last if mine else 0.24 * k)
                    chars.append(round(last, 3))
                b["L"][i] = {"who": b["lines"][i][0], "text": b["lines"][i][1], "spoken": sp,
                             "start": round(st, 3), "end": round(en, 3), "chars": chars}
                pos += len(sp)
            t += z - a
            if b.get("hold_after") in c["lines"]:
                b["hold_at"] = round(t, 3)
                t += b.get("hold", 3.0)
        b["dur"] = round(t + b.get("tail", 0.3 if b["type"] == "anim" else 0.1), 3)
        for s in b.get("steps", []):
            s["t"] = round(at(b, s.get("at", 0)) + s.get("delay", 0), 3)
        t0 += b["dur"]
    cfg["total"] = round(t0, 3)


def at(b, a):
    """at: 秒 | [行号] 行首 | [行号,"end"] 行尾 | [行号,"词",第几次]"""
    if isinstance(a, (int, float)):
        return float(a)
    ln = b["L"][a[0]]
    if len(a) == 1:
        return ln["start"]
    if a[1] == "end":
        return ln["end"]
    idx, n = -1, (a[2] if len(a) > 2 else 0)
    for _ in range(n + 1):
        idx = ln["text"].find(a[1], idx + 1)
    if idx < 0:
        raise SystemExit(f"{b['id']} 第{a[0]}行找不到「{a[1]}」")
    if len(ln["spoken"]) != len(ln["text"]):
        idx = round(idx * len(ln["spoken"]) / len(ln["text"]))
    return ln["start"] + ln["chars"][min(idx, len(ln["chars"]) - 1)]


def page_beat(cfg, b):
    return {"dur": b["dur"], "header": cfg.get("header"), "pip": PIP,
            "lines": [{"who": ln["who"], "start": ln["start"], "end": ln["end"]} for ln in b["L"]],
            "objs": json.loads(json.dumps(b["objs"])), "steps": b.get("steps", [])}


# ---------------- 动画渲染 ----------------
def _key(obj):
    src = "".join(open(os.path.join(HERE, f), encoding="utf-8").read() for f in ("math.html", "math.js"))
    return hashlib.md5((json.dumps(obj, sort_keys=True, ensure_ascii=False) + src).encode()).hexdigest()[:12]


def _open_page(p):
    from render import _chrome
    br = p.chromium.launch(executable_path=_chrome(), args=["--allow-file-access-from-files", "--font-render-hinting=none"])
    pg = br.new_page(viewport={"width": W, "height": H})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    pg.goto("file://" + os.path.join(HERE, "math.html"))
    pg.wait_for_function("window.SCENE_READY === true")
    pg.evaluate("document.fonts.ready")
    return br, pg, errs


def stills(cfg, beats, out_dir):
    from playwright.sync_api import sync_playwright
    os.makedirs(out_dir, exist_ok=True)
    files = []
    with sync_playwright() as p:
        br, pg, errs = _open_page(p)
        for b in beats:
            pb = page_beat(cfg, b)
            pg.evaluate("b => window.load(b)", pb)
            ts = sorted({min(b["dur"] - 0.1, s["t"] + 0.9) for s in pb["steps"]} | {b["dur"] - 0.15})
            for t in ts:
                pg.evaluate("t => window.seek(t)", t)
                f = os.path.join(out_dir, f"{b['id']}_{t:05.1f}.png")
                pg.screenshot(path=f)
                files.append(f)
        if errs:
            print("  页面错误:", errs[:5])
        br.close()
    return files


def render_anims(cfg, beats, adir):
    from playwright.sync_api import sync_playwright
    os.makedirs(adir, exist_ok=True)
    todo = []
    for b in beats:
        pb = page_beat(cfg, b)
        b["seg_src"] = os.path.join(adir, f"{b['id']}_{_key(pb)}.mp4")
        if not os.path.exists(b["seg_src"]):
            todo.append((b, pb))
    if not todo:
        return
    with sync_playwright() as p:
        br, pg, errs = _open_page(p)
        for b, pb in todo:
            pg.evaluate("b => window.load(b)", pb)
            n = int(b["dur"] * FPS + 0.999)
            tmp = b["seg_src"] + ".part.mp4"
            enc = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                                    "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                                    "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
            for i in range(n):
                pg.evaluate("t => window.seek(t)", i / FPS)
                enc.stdin.write(pg.screenshot(type="jpeg", quality=94))
            enc.stdin.close()
            enc.wait()
            os.replace(tmp, b["seg_src"])
            print(f"  动画 ✔ {b['id']}  {b['dur']:.1f}s", flush=True)
        if errs:
            print("  页面错误:", errs[:5])
        br.close()


# ---------------- 配音镜头生成 ----------------
def gen_images(gdir, clips, regen):
    """同一提示词只出一张首帧图（画中画镜头共用同一个教室场景，背景一致）。"""
    reps = {}
    for c in clips:
        reps.setdefault(c["image_prompt"], {"id": c["id"], "image_prompt": c["image_prompt"]})
        if c["id"] in regen:
            reps[c["image_prompt"]]["id"] = c["id"]
    K.gen_images(gdir, list(reps.values()), regen)
    for c in clips:
        r = reps[c["image_prompt"]]
        c["img"], c["img_url"] = r["img"], r["img_url"]
    return list(reps.values())


# ---------------- 合成 ----------------
def _piece(c, kind, dst):
    """配音镜头按说话区间裁切：3d 整屏，anim 取中间一条缩成画中画。音频 48k 立体声 PCM。"""
    if kind == "3d":
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
    else:
        ch = round(720 * PIP["h"] / PIP["w"])
        vf = (f"scale=720:-2,crop=720:{ch}:0:'max(0,min(ih-{ch},ih*{PIP_CROP_Y}-{ch // 2}))',"
              f"scale={PIP['w']}:{PIP['h']}:flags=lanczos,setsar=1")
    d = c["z"] - c["a"]
    ff(["-ss", f"{c['a']:.3f}", "-t", f"{d:.3f}", "-i", c["video"], "-vf", f"fps={FPS},{vf}",
        "-af", f"aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.05,afade=t=out:st={max(0, d - 0.12):.3f}:d=0.12",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", dst])


def _freeze(src, dur, dst):
    """取 src 最后一帧定格 dur 秒，配静音。"""
    png = dst + ".png"
    ff(["-sseof", "-0.3", "-i", src, "-update", "1", "-q:v", "2", png])
    ff(["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", png, "-f", "lavfi", "-t", f"{dur:.3f}",
        "-i", "anullsrc=r=48000:cl=stereo", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "pcm_s16le", "-shortest", dst])
    os.remove(png)


def _concat(files, dst):
    lst = dst + ".txt"
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    ff(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", dst])
    os.remove(lst)


def pip_mask(path):
    from PIL import Image, ImageDraw
    m = Image.new("L", (PIP["w"], PIP["h"]), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, PIP["w"] - 1, PIP["h"] - 1), radius=28, fill=255)
    m.save(path)


def assemble(cfg, work, out_path):
    beats, total = cfg["beats"], cfg["total"]
    mask = os.path.join(work, "pip_mask.png")
    pip_mask(mask)
    segs, tmp = [], []
    for bi, b in enumerate(beats):
        pieces = []
        for c in b["clips"]:
            p = os.path.join(work, f"p_{c['id']}.mkv")
            _piece(c, b["type"], p)
            pieces.append(p)
            if b.get("hold_after") in c["lines"]:
                f = os.path.join(work, f"p_{c['id']}_hold.mkv")
                _freeze(p, b.get("hold", 3.0), f)
                pieces.append(f)
        rest = b["dur"] - sum(probe_dur(p) for p in pieces)
        if rest > 0.04:
            f = os.path.join(work, f"p_{b['id']}_tail.mkv")
            _freeze(pieces[-1], rest, f)
            pieces.append(f)
        av = os.path.join(work, f"av_{bi:02d}.mkv")
        _concat(pieces, av)
        tmp += pieces + [av]
        seg = os.path.join(work, f"seg_{bi:02d}.mkv")
        d = f"{b['dur']:.3f}"
        if b["type"] == "3d":
            ff(["-i", av, "-vf", f"fps={FPS},trim=duration={d}", "-af", f"apad,atrim=duration={d}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", seg])
        else:
            ff(["-i", b["seg_src"], "-i", av, "-loop", "1", "-i", mask, "-filter_complex",
                f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=duration={d}[bg];"
                f"[2:v]format=gray[m];[1:v]format=yuva420p[pv];[pv][m]alphamerge[p];"
                f"[bg][p]overlay=x={PIP['x']}:y={PIP['y']}:shortest=0:eof_action=repeat,trim=duration={d}[v]",
                "-map", "[v]", "-map", "1:a", "-af", f"apad,atrim=duration={d}", "-t", d,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", seg])
        segs.append(seg)
    body = os.path.join(work, "body.mkv")
    _concat(segs, body)
    voice = os.path.join(work, "voice.wav")
    ff(["-i", body, "-vn", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", voice])
    sfx = []
    for b in beats:
        for s in b.get("steps", []):
            if s.get("sfx"):
                sfx.append((b["t0"] + s["t"], s["sfx"], s.get("gain", 0.5), 0.0))
        if "hold_at" in b:
            n = int(round(b.get("hold", 3.0)))
            sfx += [(b["t0"] + b["hold_at"] + k * b.get("hold", 3.0) / n, "tick", 0.5, 0.0) for k in range(n)]
    mixwav = os.path.join(work, "mix.wav")
    audio.write_wav(mixwav, audio.mix(total, [(0.0, voice)], sfx, cfg.get("bgm_volume", 0.12), cfg.get("bgm", "playful")))
    ass = os.path.join(work, "sub.ass")
    write_ass(cfg, ass)
    inputs, fc, cur = ["-i", body, "-i", mixwav], [], "[0:v]"
    b0 = beats[0]
    if b0.get("title_png"):
        box, ta, tz = b0["title_box"], 0.2, b0["dur"] - 0.3
        inputs += ["-loop", "1", "-t", f"{total:.3f}", "-i", b0["title_png"]]
        fc.append(f"[2:v]format=rgba,fade=t=in:st={ta}:d=0.35:alpha=1,fade=t=out:st={tz - 0.3:.2f}:d=0.3:alpha=1[c2]")
        fc.append(f"{cur}[c2]overlay=x={box['x']}:y='{box['y']}+(1-min(1,(t-{ta})/0.35))*40':enable='between(t,{ta},{tz:.2f})'[v2]")
        cur = "[v2]"
    fc.append(f"{cur}ass={ass}:fontsdir={K.FONTS},fade=t=in:st=0:d=0.4,fade=t=out:st={total - 0.7:.2f}:d=0.7[vout]")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    part = out_path + ".part.mp4"
    ff([*inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "1:a", "-t", f"{total:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", part])
    os.replace(part, out_path)
    for f in tmp + segs + [body]:
        os.remove(f)
    print(f"  ✔ {out_path}  {probe_dur(out_path):.1f}s")


# ---------------- 字幕 ----------------
def write_ass(cfg, path):
    col = {"柚": "&H0040D8FF", "墨": "&H00FFD08A"}
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cnt,Noto Sans CJK SC,230,&H0033D4FF,&H0033D4FF,&H00123A6B,&H90000000,1,0,0,0,100,100,0,0,1,14,6,5,0,0,0,1
Style: Think,Noto Sans CJK SC,76,&H00FFFFFF,&H00FFFFFF,&H000C59E8,&H90000000,1,0,0,0,100,100,4,0,1,9,4,5,0,0,0,1
Style: Sub,LXGW WenKai,58,&H00FFFFFF,&H00FFFFFF,&H00202020,&H90000000,1,0,0,0,100,100,2,0,1,5,2,2,60,60,200,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    spans = [[b["t0"] + ln["start"] - 0.08, b["t0"] + ln["end"] + 0.3, ln["who"], ln["text"]]
             for b in cfg["beats"] for ln in b["L"]]
    for cur, nxt in zip(spans, spans[1:]):
        cur[1] = min(cur[1], nxt[0] - 0.02)
    ev = []
    for a, z, w, text in spans:
        name = K.CAST["names"][w]
        ev.append(f"Dialogue: 0,{K._ts(a)},{K._ts(z)},Sub,,0,0,0,,"
                  f"{{\\c{col[w]}}}{name}：{{\\c&H00FFFFFF&}}{K._wrap(text, len(name) + 1, 16)}")
    for b in cfg["beats"]:
        if "hold_at" in b:
            a0, hold = b["t0"] + b["hold_at"], b.get("hold", 3.0)
            y = b.get("count_y", 1110) * 0.9 + 30
            ev.append(f"Dialogue: 1,{K._ts(a0)},{K._ts(a0 + hold - 0.1)},Think,,0,0,0,,{{\\pos(540,1680)\\fad(200,150)}}想一想")
            n = int(round(hold))
            for k in range(n):
                ev.append(f"Dialogue: 1,{K._ts(a0 + k * hold / n)},{K._ts(a0 + (k + 1) * hold / n - 0.05)},Cnt,,0,0,0,,"
                          f"{{\\pos(540,{y:.0f})\\fscx130\\fscy130\\t(0,250,\\fscx100\\fscy100)}}{n - k}")
    open(path, "w", encoding="utf-8").write(head + "\n".join(ev) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kdir")
    ap.add_argument("--ep", type=int, default=1)
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--images", action="store_true")
    ap.add_argument("--gen-only", action="store_true")
    ap.add_argument("--regen", default="")
    ap.add_argument("--regen-video", default="")
    a = ap.parse_args()
    kdir = os.path.abspath(a.kdir)
    link = os.path.join(kdir, ".cache", "kpmath")
    if not os.path.exists(link):
        tgt = os.path.join("/root/data/disk/gv-build/知识点数学", os.path.relpath(kdir, os.path.join(ROOT, "knowledge")))
        os.makedirs(tgt, exist_ok=True)
        os.makedirs(os.path.dirname(link), exist_ok=True)
        os.symlink(tgt, link)
    work = os.path.join(link, f"ep{a.ep}")
    os.makedirs(work, exist_ok=True)
    cfg = load(kdir, a.ep)
    beats, clips = cfg["beats"], all_clips(cfg)
    anims = [b for b in beats if b["type"] == "anim"]
    regen = set(filter(None, a.regen.split(",")))
    regen_v = regen | set(filter(None, a.regen_video.split(",")))
    gdir = os.path.join(link, "gen")
    vroot = os.path.join(link, "v")
    print(f"  {len(clips)} 个配音镜头：" + "  ".join(f"{c['id']}({c['clip']}s)" for c in clips))
    if a.stills:
        if os.path.isdir(os.path.join(vroot, ".cache", "gen")):  # 已生成的配音镜头直接用真实时长
            for c in clips:
                c["video"] = next((os.path.join(vroot, ".cache", "gen", f) for f in sorted(os.listdir(os.path.join(vroot, ".cache", "gen")))
                                   if f.startswith(c["id"] + "_") and f.endswith(".mp4")), None)
        timeline(cfg)
        files = stills(cfg, anims, os.path.join(work, "stills"))
        out = os.path.join(work, "contact_stills.png")
        subprocess.run([sys.executable, os.path.join(ENGINE, "contact.py"), out, *files, "--cols", "6", "--w", "260"], check=True)
        print("  ✔", out)
        return
    K.cast_ok()
    reps = gen_images(gdir, clips, regen)
    if a.images:
        print("  ✔", K.contact(reps, "img", os.path.join(work, "contact_images.png")))
        return
    os.makedirs(os.path.join(vroot, ".cache"), exist_ok=True)
    if not os.path.exists(os.path.join(vroot, ".cache", "gen")):
        os.symlink(gdir, os.path.join(vroot, ".cache", "gen"))
    build_ai.gen_videos(vroot, clips, regen=regen_v, wait_quota=True)
    missing = [c["id"] for c in clips if not c.get("video")]
    if missing:
        raise SystemExit(f"这些配音镜头没生成：{missing}")
    for _ in range(2):  # 几乎没念出台词的镜头（吻合度 <0.4，常见于模型不说话/说别的）自动重做，最多两轮
        bad = []
        for c in clips:
            align(c)
            if c["score"] < 0.4:
                bad.append(c)
        if not bad:
            break
        print("  自动重做吻合度过低的配音镜头：" + ", ".join(f"{c['id']}={c['score']:.2f}" for c in bad), flush=True)
        build_ai.gen_videos(vroot, bad, regen={c["id"] for c in bad}, wait_quota=True)
    timeline(cfg)
    for c in clips:
        flag = "" if c["score"] >= 0.75 else f"   ← 可能念错/漏句，考虑 --regen-video {c['id']}"
        print(f"  {c['id']:14s} 吻合度 {c['score']:.2f}  用 {c['a']:.1f}–{c['z']:.1f}s / {c['vdur']:.1f}s{flag}")
        mid = c["video"] + ".mid.png"
        if not os.path.exists(mid) or os.path.getmtime(mid) < os.path.getmtime(c["video"]):
            ff(["-ss", "2.5", "-i", c["video"], "-frames:v", "1", mid])
        c["mid"] = mid
    print("  ✔", K.contact(clips, "mid", os.path.join(work, "contact_videos.png")))
    for b in beats:
        print(f"  {b['id']:14s} {b['type']:4s} {b['dur']:5.1f}s")
    print(f"  合计 {cfg['total']:.1f}s")
    if a.gen_only:
        return
    render_anims(cfg, anims, os.path.join(link, "anim"))
    if beats[0].get("title"):
        tcfg = {"volume": cfg["volume"], "lesson_no": cfg.get("lesson_no"), "lesson_title": cfg["lesson_title"],
                "ep_title": cfg["ep_title"], "title_tag": cfg.get("title_tag"), "shots": [beats[0]]}
        K.render_cards(tcfg, os.path.join(work, "cards"))
    rel = os.path.relpath(os.path.dirname(kdir), os.path.join(ROOT, "knowledge"))
    out = os.path.join(ROOT, "output", "知识点", rel, f"{os.path.basename(kdir)}_{a.ep}{cfg['ep_title']}_竖屏.mp4")
    assemble(cfg, work, out)


if __name__ == "__main__":
    main()
