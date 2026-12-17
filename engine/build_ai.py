"""写实 AI 版一键出片（默认竖屏）：
  timing（原文逐字校验）→ 每个镜头首帧图（agnes-image）→ 图生视频（agnes-video）→ ffmpeg 拼接 + ASS 卡拉OK字幕 + 混音。
还没生成视频的镜头自动用首帧图做慢推（Ken Burns）占位，方便先看整体节奏。

用法：
  python3 engine/build_ai.py <课目录>                 全流程（图 → 视频 → 合成）
  python3 engine/build_ai.py <课目录> --images        只生成首帧图（并出联系表）
  python3 engine/build_ai.py <课目录> --no-video      不调视频接口，用图片占位直接合成
  python3 engine/build_ai.py <课目录> --regen 08_birds,11_bellring   重新生成指定镜头（图+视频）
  python3 engine/build_ai.py <课目录> --regen-video 08_birds         只重新生成视频
  python3 engine/build_ai.py <课目录> --shots 01_title,02_hillside   只处理这些镜头的生成
"""
import argparse
import http.client
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agnes  # noqa: E402
import build  # noqa: E402
import subtitle_ass  # noqa: E402
import imageio_ffmpeg  # noqa: E402

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "engine", "fonts")
W, H, FPS = 1080, 1920, 30
XF = 0.6  # 镜头交叉淡化时长


def ff(args, cwd=None):
    r = subprocess.run([FFMPEG, "-y", "-loglevel", "error", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("ffmpeg 失败: " + r.stderr[-1500:])


def probe_dur(path):
    r = subprocess.run([FFMPEG, "-i", path], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


# ---------------- 分镜 ----------------
def load_shots(lesson_dir, timing):
    S = json.load(open(os.path.join(lesson_dir, "shots.json"), encoding="utf-8"))
    sents = {it["idx"]: it for it in timing["items"] if it["kind"] == "sent"}
    total = timing["duration"]
    shots = S["shots"]
    for sh in shots:
        a = sh["at"]
        if "t" in a:
            t = a["t"] if a["t"] >= 0 else total + a["t"]
        else:
            ts = build.word_times(sents[a["s"]], a["word"]) if a.get("word") else [sents[a["s"]]["start"]]
            if not ts:
                raise ValueError(f"镜头 {sh['id']} 的锚点没找到：{a}")
            t = ts[0] + a.get("offset", -0.35)
        sh["start"] = round(max(0.0, t), 3)
    shots.sort(key=lambda s: s["start"])
    shots[0]["start"] = 0.0
    for i, sh in enumerate(shots):
        sh["end"] = shots[i + 1]["start"] if i + 1 < len(shots) else total
        sh["dur"] = round(sh["end"] - sh["start"], 3)
        if sh["dur"] < 1.0:
            raise ValueError(f"镜头 {sh['id']} 太短：{sh['dur']}s")
        if not sh.get("clip"):
            # 自动时长：生成片段最多慢放 1.15 倍刚好覆盖镜头（4–12 秒）
            import math
            sh["clip"] = int(min(12, max(4, math.ceil((sh["dur"] + XF) / 1.15))))

    def fill(txt):
        return re.sub(r"\{(\w+)\}", lambda m: S["cast"].get(m.group(1), m.group(0)), txt)

    for sh in shots:
        sh["image_prompt"] = sh.get("image_style", S["style"]) + ". " + fill(sh["image"])
        sh["video_prompt"] = fill(sh["motion"]) + ". " + S["video_style"]
    return shots


# ---------------- 生成 ----------------
def gen_images(lesson_dir, shots, regen=()):
    out = os.path.join(lesson_dir, ".cache", "gen")

    import threading
    tl, counter, lock = threading.local(), [0], threading.Lock()

    def one(sh):
        if not hasattr(tl, "acct"):
            with lock:
                tl.acct = counter[0] % len(agnes.ACCOUNTS)
                counter[0] += 1
        try:
            p, url = agnes.image(sh["image_prompt"], out, tag=sh["id"], regen=sh["id"] in regen, acct=tl.acct)
        except agnes.AgnesError as e:
            if "quota" in str(e):
                raise
            failed.append(sh["id"])
            return sh["id"] + " ✘ " + str(e)
        sh["img"], sh["img_url"] = p, url
        return sh["id"]

    failed = []
    with ThreadPoolExecutor(len(agnes.ACCOUNTS)) as ex:
        for sid in ex.map(one, shots):
            print("  图 ✔" if " ✘ " not in sid else "  图", sid)
    if failed:
        raise agnes.AgnesError("首帧图失败（改提示词后重跑）: " + ",".join(failed))


def gen_videos(lesson_dir, shots, regen=(), wait_quota=False, workers=2):
    """每个账号各开 workers 个线程，线程按编号固定绑定账号。.env 的 AGNES_WORKERS 可覆盖。"""
    import agnes as _ag
    workers = int(_ag.ENV.get("AGNES_WORKERS", workers))
    import threading
    out = os.path.join(lesson_dir, ".cache", "gen")
    stop = {"quota": False}
    n_acct = len(agnes.ACCOUNTS)
    tl, counter, lock = threading.local(), [0], threading.Lock()

    def my_acct():
        if not hasattr(tl, "acct"):
            with lock:
                tl.acct = counter[0] % n_acct
                counter[0] += 1
        return tl.acct

    def one(sh):
        if stop["quota"]:
            return sh["id"], None
        if wait_quota:  # 批量模式：按账号空闲槽位动态分配（夜间每 key 并发更多，见 agnes.slot）
            with agnes.slot() as acct:
                return one_acct(sh, acct)
        return one_acct(sh, my_acct())

    def one_acct(sh, acct):
        while wait_quota:
            try:
                p = agnes.video(sh["video_prompt"], out, image_url=sh["img_url"], duration=sh.get("clip", 5),
                                tag=sh["id"], regen=sh["id"] in regen, acct=acct)
                tl.backoff = 30
                return sh["id"], p
            except agnes.AgnesError as e:
                msg = str(e)
                import random
                if "queue_full" in msg or "队列" in msg:
                    if time.time() - getattr(tl, "qf_log", 0) > 600:  # 每 10 分钟记一次，免得日志长时间没动静看着像卡死
                        tl.qf_log = time.time()
                        print(f"  … 服务端视频队列已满，账号 {acct} 持续重试", time.strftime("%H:%M"), flush=True)
                    time.sleep(random.uniform(20, 30))  # 免费档队列满：随机错开重试
                    continue
                if "rate_limit" in msg or "rate exceeds" in msg or "速率" in msg:
                    # 限流：指数退避 60s → 120s → 240s → 300s 封顶，提交成功后归零
                    tl.backoff = min(300, getattr(tl, "backoff", 30) * 2)
                    print(f"  … 限流，账号 {acct} 等 {tl.backoff}s", time.strftime("%H:%M"), flush=True)
                    time.sleep(tl.backoff + random.uniform(0, 15))
                    continue
                if "quota" in msg or "Credits" in msg or "429" in msg:
                    print(f"  … {sh['id']} 额度暂不可用，10 分钟后重试", time.strftime("%H:%M"), flush=True)
                    time.sleep(600)
                    continue
                if "视频任务失败" in msg and sh.get("_vfail", 0) < 2:  # 服务端偶发 upload_failed：失败任务已从 meta 清掉，重新提交
                    sh["_vfail"] = sh.get("_vfail", 0) + 1
                    print(f"  … {sh['id']} 视频任务失败，重新提交（第 {sh['_vfail']} 次）：{msg[:80]}", flush=True)
                    continue
                print(f"  ! {sh['id']} 视频失败：{e}", flush=True)
                return sh["id"], None
            except (OSError, http.client.HTTPException) as e:  # SSL EOF / 断连 / 超时（URLError 是 OSError 子类）
                # 2026-12-04 六下 11/15 因一次 SSL EOF 整课退出；已提交的任务有 meta，重进 video() 会续查不重复提交
                print(f"  … {sh['id']} 网络错误，45s 后重试：{str(e)[:100]}", time.strftime("%H:%M"), flush=True)
                time.sleep(45)
                continue
        try:
            p = agnes.video(sh["video_prompt"], out, image_url=sh["img_url"], duration=sh.get("clip", 5),
                            tag=sh["id"], regen=sh["id"] in regen)
            return sh["id"], p
        except agnes.AgnesError as e:
            if "quota" in str(e) or "blocked" in str(e) or "Credits" in str(e):
                stop["quota"] = True
                print("  ! 视频接口不可用（额度不足或模型未开通），剩余镜头先用图片占位：", str(e)[:120])
            else:
                print(f"  ! {sh['id']} 视频失败：{e}")
            return sh["id"], None

    pool = max(workers, agnes.NIGHT_WORKERS) * n_acct if wait_quota else workers * n_acct
    with ThreadPoolExecutor(pool) as ex:
        for sid, p in ex.map(one, shots):
            for sh in shots:
                if sh["id"] == sid:
                    sh["video"] = p


def cached_video(lesson_dir, sh):
    """不调接口，只找已经下载好的视频（任意模型）。"""
    for m in agnes.ALL_VIDEO_MODELS:
        ident = {"p": sh["video_prompt"], "i": sh.get("img_url"), "d": sh.get("clip", 5), "m": m, "x": {}}
        p = os.path.join(lesson_dir, ".cache", "gen", f"{sh['id']}_{agnes._key(ident)}.mp4")
        if os.path.exists(p):
            return p
    # 镜头时长变了（如改成吟诵后句子变长）导致自动 clip 不同：退而用同提示词同首帧图的其他时长版本，取最长的
    for d in range(12, 3, -1):
        for m in agnes.ALL_VIDEO_MODELS:
            ident = {"p": sh["video_prompt"], "i": sh.get("img_url"), "d": d, "m": m, "x": {}}
            p = os.path.join(lesson_dir, ".cache", "gen", f"{sh['id']}_{agnes._key(ident)}.mp4")
            if os.path.exists(p):
                return p
    return None


# ---------------- 合成 ----------------
def make_segment(sh, path):
    L = sh["dur"] + XF
    n = int(round(L * FPS))
    cover = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
    if sh.get("video"):
        c = probe_dur(sh["video"]) or sh.get("clip", 5)
        f = min(max(L / c, 1.0), 1.35)  # 不够长就慢放，最多 0.74 倍速
        vf = f"setpts={f:.4f}*PTS,fps={FPS},{cover},tpad=stop_mode=clone:stop_duration={L:.2f},trim=end_frame={n}"
        ff(["-i", sh["video"], "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
            "-pix_fmt", "yuv420p", path])
    else:
        # 图片慢推占位：先放大到 2 倍再 zoompan，避免抖动
        z = "min(1+0.0009*on,1.14)" if hash(sh["id"]) % 2 else "max(1.14-0.0009*on,1)"
        vf = (f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase:flags=lanczos,crop={W * 2}:{H * 2},"
              f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},setsar=1")
        ff(["-loop", "1", "-i", sh["img"], "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "16", "-pix_fmt", "yuv420p", path])


def build_ambience(cache, shots, total, cfg):
    """把每个镜头 AI 视频自带的现场声（雨声、动物叫、人群声……）按镜头时间排成一条环境音轨。
    人声（视频模型偶尔生成的英文台词/喊叫）先用 speechscan.py 检测出来静音；没检测过的镜头不用。
    script.json 里 "amb_volume": 0 可以关掉，"amb_mute": [镜头id] 可以单独静音某些镜头。"""
    import json
    import wave
    import numpy as np
    import audio
    if cfg.get("amb_volume", 0.7) <= 0:
        return None
    SR = audio.SR
    vids = [sh["video"] for sh in shots if sh.get("video")]
    asr = os.path.join(ROOT, ".venv-asr", "bin", "python")
    if os.path.exists(asr) and vids:
        subprocess.run([asr, os.path.join(HERE, "speechscan.py"), FFMPEG, *vids],
                       env={**{k: v for k, v in os.environ.items() if k.lower() != "all_proxy"}, "HF_HUB_OFFLINE": "1"})  # ALL_PROXY=socks5 时 hf 联网检查会报错
    mute = set(cfg.get("amb_mute", []))
    out = np.zeros((int((total + 2) * SR), 2), np.float32)  # float32：长课省内存
    acc, used = 0.0, 0
    for sh in shots:
        L = sh["dur"] + XF
        v = sh.get("video")
        meta = (v or "") + ".speech.json"
        if v and sh["id"] not in mute and os.path.exists(meta):
            c = probe_dur(v) or sh.get("clip", 5)
            f = min(max(L / c, 1.0), 1.35)
            wav = os.path.join(cache, f"amb_{sh['id']}.wav")
            try:
                ff(["-i", v, "-vn", "-af", f"atempo={1 / f:.4f},apad", "-t", f"{L:.3f}", "-ac", "2",
                    "-ar", str(SR), "-c:a", "pcm_s16le", wav])
                with wave.open(wav) as w:
                    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768
            except Exception:
                x = None
            if x is not None and len(x):
                x = x.copy()
                env = np.ones(len(x), np.float32)
                for a, b in json.load(open(meta))["speech"]:
                    i0, i1 = int(max(0, a * f - 0.3) * SR), int((b * f + 0.3) * SR)
                    env[i0:i1] = 0
                env = audio._box(env, int(0.08 * SR))  # 静音边缘平滑
                x *= env[:, None]
                live = np.abs(x).max(1) > 1e-4
                if live.mean() > 0.3:
                    rms = np.sqrt((x[live] ** 2).mean())
                    g = np.clip(10 ** (-26 / 20) / max(rms, 1e-6), 10 ** (-12 / 20), 10 ** (10 / 20))
                    x *= g
                    k = int(XF * SR)
                    ramp = np.linspace(0, 1, k)[:, None]
                    x[:k] *= ramp
                    x[-k:] *= ramp[::-1]
                    i = int(acc * SR)
                    out[i:i + len(x)] += x[: len(out) - i]
                    used += 1
        acc += sh["dur"]
    print(f"  环境音：{used}/{len(shots)} 个镜头使用视频现场声")
    return out[: int(total * SR)] if used else None


def assemble(lesson_dir, timing, cfg, shots, out_path):
    """全机同一时间只合成一课（混音已改 float32，16 分钟的课峰值约 2GB；两课同时仍可能把 8GB 机器吃满）。"""
    import fcntl
    lockf = open(os.path.join(ROOT, ".cache_assemble.lock"), "w")
    t0 = time.time()
    fcntl.flock(lockf, fcntl.LOCK_EX)
    if time.time() - t0 > 1:
        print(f"  （等其他课合成完，排队 {time.time() - t0:.0f}s）")
    try:
        return _assemble(lesson_dir, timing, cfg, shots, out_path)
    finally:
        fcntl.flock(lockf, fcntl.LOCK_UN)


CHUNK = 6  # xfade 每组最多几路


def xfade_chain(paths, durs, out):
    """paths[i] 长 durs[i]+XF；输出长 sum(durs)+XF，镜头间 XF 秒交叉淡化。"""
    inputs, fc, cur, acc = [], [], "[0:v]", 0.0
    for p in paths:
        inputs += ["-threads", "1", "-i", p]
    for i in range(1, len(paths)):
        acc += durs[i - 1]
        fc.append(f"{cur}[{i}:v]xfade=transition=fade:duration={XF}:offset={acc:.3f}[x{i}]")
        cur = f"[x{i}]"
    ff([*inputs, "-filter_threads", "1", "-filter_complex", ";".join(fc), "-map", cur,
        "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", out])


def _assemble(lesson_dir, timing, cfg, shots, out_path):
    cache = os.path.join(lesson_dir, ".cache", "ai_build")
    big = "/root/data/disk/gv-build"
    if not os.path.exists(cache) and os.path.isdir(os.path.dirname(big)):  # 临时文件放数据盘
        tgt = os.path.join(big, os.path.relpath(os.path.abspath(lesson_dir), os.path.join(ROOT, "lessons")))
        os.makedirs(tgt, exist_ok=True)
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        os.symlink(tgt, cache)
    os.makedirs(cache, exist_ok=True)
    segs = []
    for i, sh in enumerate(shots):
        p = os.path.join(cache, f"seg_{i:02d}.mp4")
        make_segment(sh, p)
        segs.append(p)
        print(f"  片段 {i + 1}/{len(shots)} {sh['id']} {'视频' if sh.get('video') else '图片占位'} {sh['dur']:.1f}s")
    # xfade 分组拼接：一次最多 CHUNK 路 1080p 同时解码（32 路一起解码会吃到 5GB+，8GB 机器被 OOM）
    durs = [sh["dur"] for sh in shots]
    total = timing["duration"]
    level = 0
    while len(segs) > 1:
        nxt, nd = [], []
        for g in range(0, len(segs), CHUNK):
            gs, gd = segs[g:g + CHUNK], durs[g:g + CHUNK]
            if len(gs) == 1:
                nxt.append(gs[0]); nd.append(gd[0]); continue
            out = os.path.join(cache, f"chunk_{level}_{g // CHUNK:02d}.mp4")
            xfade_chain(gs, gd, out)
            nxt.append(out); nd.append(sum(gd))
        segs, durs, level = nxt, nd, level + 1
    body = os.path.join(cache, "body.mp4")
    ff(["-threads", "1", "-i", segs[0], "-vf",
        f"trim=duration={total:.3f},fade=t=in:st=0:d=1.0,fade=t=out:st={total - 1.5:.3f}:d=1.5",
        "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", body])
    for f in os.listdir(cache):  # 中间分组文件用完即删，省磁盘
        if f.startswith("chunk_"):
            os.remove(os.path.join(cache, f))
    # 字幕 + 音频
    subtitle_ass.build_ass(timing, W, H, os.path.join(cache, "sub.ass"))
    amb = build_ambience(cache, shots, timing["duration"], cfg)
    wav = build.build_audio(lesson_dir, timing, cfg, amb)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    ff(["-i", "body.mp4", "-i", wav, "-vf", f"ass=sub.ass:fontsdir={FONTS}", "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", os.path.abspath(out_path)], cwd=cache)
    print("  ✔", out_path)


def contact_sheet(lesson_dir, shots, key, out_name):
    from PIL import Image, ImageDraw
    tw, th, cols = 270, 480, 7
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 30)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, sh in enumerate(shots):
        p = sh.get(key)
        if not p:
            continue
        if p.endswith(".mp4"):
            fr = p + ".mid.png"
            ff(["-ss", str(probe_dur(p) / 2), "-i", p, "-frames:v", "1", fr])
            p = fr
        im = Image.open(p).convert("RGB")
        im = im.resize((tw, int(im.height * tw / im.width)))
        x, y = i % cols * tw, i // cols * (th + 30)
        sheet.paste(im.crop((0, 0, tw, th)), (x, y + 30))
        d.text((x + 6, y + 8), sh["id"], fill=(255, 220, 120))
    path = os.path.join(lesson_dir, ".cache", out_name)
    sheet.save(path)
    print("  联系表", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lesson")
    ap.add_argument("--images", action="store_true", help="只生成首帧图")
    ap.add_argument("--no-video", action="store_true", help="不调视频接口")
    ap.add_argument("--regen", default="")
    ap.add_argument("--regen-video", default="")
    ap.add_argument("--shots", default="")
    ap.add_argument("--wait-quota", action="store_true", help="额度不足时每 10 分钟重试，直到全部生成")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--gen-only", action="store_true", help="只生成图和视频，不合成（合成另跑 --no-video）")
    a = ap.parse_args()
    lesson = os.path.abspath(a.lesson)
    t0 = time.time()
    timing, cfg = build.build_timing(lesson)
    print(f"  总时长 {timing['duration']:.1f}s")
    shots = load_shots(lesson, timing)
    regen = set(filter(None, a.regen.split(",")))
    regen_v = regen | set(filter(None, a.regen_video.split(",")))
    sel = set(filter(None, a.shots.split(","))) or {s["id"] for s in shots}
    for sh in shots:
        print(f"  {sh['id']:<20} {sh['start']:6.1f}–{sh['end']:6.1f}  {sh['dur']:4.1f}s")
    gen_images(lesson, [s for s in shots if s["id"] in sel], regen)
    for sh in shots:
        if "img" not in sh:
            gen_images(lesson, [sh])
    if a.images:
        contact_sheet(lesson, shots, "img", "contact_images.png")
        return
    if not a.no_video:
        gen_videos(lesson, [s for s in shots if s["id"] in sel], regen_v, a.wait_quota, a.workers)
    for sh in shots:
        if not sh.get("video"):
            sh["video"] = cached_video(lesson, sh)
    if a.gen_only:
        missing = [s["id"] for s in shots if not s.get("video")]
        print("  生成完成" + (f"，缺视频：{missing}" if missing else "，全部镜头已有视频"), flush=True)
        return
    contact_sheet(lesson, shots, "video", "contact_videos.png") if any(s.get("video") for s in shots) else None
    rel = os.path.relpath(lesson, os.path.join(ROOT, "lessons"))
    subj_vol, name = os.path.split(rel)
    out = os.path.join(ROOT, "output", subj_vol, name + "_竖屏.mp4")
    assemble(lesson, timing, cfg, shots, out)
    print(f"  用时 {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
