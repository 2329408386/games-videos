"""知识点 3D 动画版（对话式）：固定原创主持人 柚柚（小兔）+ 墨点儿（小企鹅），Agnes 生成画面和角色对白声音。

流程：定妆图(knowledge/_cast) → 每镜头首帧图（参考定妆图）→ 图生视频（模型直接说中文对白、对口型）
     → ASR 核对台词 → 拼接 + 知识卡片 + 字幕 + 轻 BGM。

用法：
  python3 engine/kp3d/build_kp3d.py <知识点目录> --ep 1 --images     只出首帧图 + 联系表
  python3 engine/kp3d/build_kp3d.py <知识点目录> --ep 1 --gen-only   生成图和视频，ASR 核对
  python3 engine/kp3d/build_kp3d.py <知识点目录> --ep 1              全流程出片
  --regen 05_seacucumber,06_polyphone  重做首帧图+视频；--regen-video id  只重做视频
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(HERE)
ROOT = os.path.dirname(ENGINE)
sys.path.insert(0, ENGINE)
import agnes  # noqa: E402
import audio  # noqa: E402
import build_ai  # noqa: E402
from build_ai import ff, probe_dur, FFMPEG  # noqa: E402

W, H, FPS = 1080, 1920, 30
FONTS = os.path.join(ENGINE, "fonts")
CAST = json.load(open(os.path.join(ROOT, "knowledge", "_cast", "cast.json"), encoding="utf-8"))
PUNCT = re.compile(r"[\s，。！？；：、…—“”‘’《》（）,.!?;:\"'·]")


def load(kdir, ep):
    cfg = json.load(open(os.path.join(kdir, f"ep{ep}_3d.json"), encoding="utf-8"))
    for sh in cfg["shots"]:
        say = sh.get("say", {})
        sh["spoken"] = [say.get(str(i), t) for i, (_, t) in enumerate(sh["lines"])]
        n = sum(len(PUNCT.sub("", s)) for s in sh["spoken"])
        sh["clip"] = int(min(12, max(5, round(n / 4.2 + 2.0))))
        sh["image_prompt"] = (f"{CAST['style']}. The same two characters from the reference image: {CAST['cast']}. "
                              f"{sh['scene']}. One single scene, not a collage.")
        dl = " ".join(f"Then {CAST['voices'][w]} says in Mandarin Chinese: “{s}”" if i else
                      f"{CAST['voices'][w][0].upper() + CAST['voices'][w][1:]} says in Mandarin Chinese: “{s}”"
                      for i, ((w, _), s) in enumerate(zip(sh["lines"], sh["spoken"])))
        sh["video_prompt"] = (f"{sh['action']} {dl} Natural lip sync, lively expressive acting, the characters keep "
                              f"exactly the same look. 3D animated feature film style, smooth camera. Audio: only these "
                              f"Mandarin Chinese lines spoken clearly by the characters plus soft natural ambient sound; "
                              f"no music, no other speech, no narration.")
    return cfg


def gen_images(gdir, shots, regen=()):
    def one(args):
        k, sh = args
        p, url = agnes.image(sh["image_prompt"], gdir, tag=sh["id"], regen=sh["id"] in regen,
                             extra={"image": CAST["ref_url"]}, acct=k % len(agnes.ACCOUNTS))
        sh["img"], sh["img_url"] = p, url
        return sh["id"]
    with ThreadPoolExecutor(len(agnes.ACCOUNTS)) as ex:
        for sid in ex.map(one, enumerate(shots)):
            print("  图 ✔", sid, flush=True)


ASR_PY = r'''
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
ffmpeg, items = sys.argv[1], json.loads(sys.argv[2])
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
for clip, out in items:
    raw = subprocess.run([ffmpeg, "-v", "error", "-i", clip, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    segs, _ = m.transcribe(a, language="zh", initial_prompt="以下是普通话的句子。", word_timestamps=True, vad_filter=True)
    res = [{"start": s.start, "end": s.end, "text": s.text} for s in segs]
    if len("".join(r["text"] for r in res)) < 20:   # 环境声大时 VAD 会吞掉人声，关掉再试
        segs, _ = m.transcribe(a, language="zh", initial_prompt="以下是普通话的句子。", word_timestamps=True, vad_filter=False)
        res2 = [{"start": s.start, "end": s.end, "text": s.text} for s in segs]
        if len("".join(r["text"] for r in res2)) > len("".join(r["text"] for r in res)):
            res = res2
    json.dump(res, open(out, "w"), ensure_ascii=False)
    print("  ASR", clip.split("/")[-1], "|", "".join(r["text"] for r in res), flush=True)
'''


def asr(shots):
    todo = [(sh["video"], sh["video"] + ".asr.json") for sh in shots
            if sh.get("video") and not (os.path.exists(sh["video"] + ".asr.json") and
                                        os.path.getmtime(sh["video"] + ".asr.json") >= os.path.getmtime(sh["video"]))]
    if todo:
        subprocess.run([os.path.join(ROOT, ".venv-asr", "bin", "python"), "-c", ASR_PY, FFMPEG, json.dumps(todo)], check=True,
                       env={**{k: v for k, v in os.environ.items() if k.lower() != "all_proxy"}, "HF_HUB_OFFLINE": "1"})  # 模型已缓存；环境里 ALL_PROXY=socks5 会让 hf 联网检查报错
    for sh in shots:
        if sh.get("video"):
            sh["asr"] = json.load(open(sh["video"] + ".asr.json"))
            got = PUNCT.sub("", "".join(s["text"] for s in sh["asr"]))
            want = PUNCT.sub("", "".join(sh["spoken"]))
            sh["score"] = round(difflib.SequenceMatcher(None, got, want).ratio(), 2)


def cast_ok():
    """定妆图链接失效时提示（远程链接可能过期）。"""
    import urllib.request, time
    for k in range(5):  # 网络偶发握手超时（2026-12-10 二上两集因此白白失败），重试几次再报错
        try:
            urllib.request.urlopen(urllib.request.Request(CAST["ref_url"], method="HEAD"), timeout=20)
            return
        except Exception as e:
            err = e
            time.sleep(15 * (k + 1))
    raise SystemExit(f"定妆图链接不可用（{err}），需要重新生成 knowledge/_cast 的 ref_url")


# ---------------- 卡片（HTML → 透明 PNG） ----------------
def render_cards(cfg, cdir):
    from playwright.sync_api import sync_playwright
    from render import _chrome
    os.makedirs(cdir, exist_ok=True)
    jobs = []
    for sh in cfg["shots"]:
        if sh.get("card"):
            jobs.append((sh["id"], {"type": "card", **sh["card"], "hideMark": bool(sh["card"].get("mark"))}))
            if sh["card"].get("mark"):  # 同一张卡再出一版带红笔符号的，讲到时叠上去
                jobs.append((sh["id"] + "_mark", {"type": "card", **sh["card"]}))
        if sh.get("title"):
            jobs.append((sh["id"] + "_title", {"type": "title", "vol": cfg["volume"], "no": cfg.get("lesson_no"),
                                                "lesson": cfg["lesson_title"], "ep": cfg["ep_title"],
                                                "tag": cfg.get("title_tag")}))
    html = "file://" + os.path.join(HERE, "card.html")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=_chrome(), args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto(html)
        pg.wait_for_function("window.READY === true")
        for name, data in jobs:
            box = pg.evaluate("d => window.draw(d)", data)
            pg.wait_for_timeout(50)
            out = os.path.join(cdir, name + ".png")
            pg.screenshot(path=out, omit_background=True, clip=box)
            for sh in cfg["shots"]:
                if name == sh["id"]:
                    sh["card_png"], sh["card_box"] = out, box
                elif name == sh["id"] + "_mark":
                    sh["mark_png"] = out
                elif name == sh["id"] + "_title":
                    sh["title_png"], sh["title_box"] = out, box
        b.close()


# ---------------- 合成 ----------------
def assemble(kdir, cfg, work, out_path):
    shots = cfg["shots"]
    segs, t = [], 0.0
    cover = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
    for i, sh in enumerate(shots):
        dur = probe_dur(sh["video"])
        speech_end = max((s["end"] for s in sh.get("asr", [])), default=dur)
        L = round(min(dur, speech_end + 0.7), 3)
        hold = float(sh.get("hold", 0))  # 练习题：定格最后一帧 hold 秒，卡片保留，屏幕倒计时“想一想”
        sh["t0"], sh["Lv"], sh["L"] = t, L, L + hold
        seg = os.path.join(work, f"seg_{i:02d}.mp4")
        vf = f"fps={FPS},{cover},trim=duration={L}" + (f",tpad=stop_mode=clone:stop_duration={hold}" if hold else "")
        af = (f"aresample=48000,aformat=channel_layouts=stereo,atrim=duration={L},afade=t=in:d=0.04,afade=t=out:st={L - 0.12}:d=0.12"
              + (f",apad=pad_dur={hold}" if hold else ""))
        ff(["-i", sh["video"], "-vf", vf, "-af", af, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
            "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", seg.replace(".mp4", ".mkv")])
        segs.append(seg.replace(".mp4", ".mkv"))
        t += L + hold
    total = round(t, 3)
    lst = os.path.join(work, "list.txt")
    open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    body = os.path.join(work, "body.mkv")
    ff(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", body])
    # 对白音轨（视频自带，响度统一）
    voice = os.path.join(work, "voice.wav")
    ff(["-i", body, "-vn", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", voice])
    stereo = audio.mix(total, [(0.0, voice)], [], cfg.get("bgm_volume", 0.16), cfg.get("bgm", "playful"))
    mixwav = os.path.join(work, "mix.wav")
    audio.write_wav(mixwav, stereo)
    # 字幕
    ass = os.path.join(work, "sub.ass")
    write_ass(shots, ass)
    # 叠卡片：每张卡在镜头开始 0.6s 后弹入，镜头结束前 0.3s 淡出
    inputs, fc, cur, k = ["-i", body, "-i", mixwav], [], "[0:v]", 2
    for sh in shots:
        for key, box_key, a, z in (("title_png", "title_box", 0.2, sh["L"] - 0.3), ("card_png", "card_box", 0.6, sh["L"] - 0.25)):
            if not sh.get(key):
                continue
            if key == "card_png" and sh.get("title_png"):
                continue
            box = sh[box_key]
            ta, tz = sh["t0"] + a, sh["t0"] + z
            inputs += ["-loop", "1", "-t", f"{total:.3f}", "-i", sh[key]]
            fc.append(f"[{k}:v]format=rgba,fade=t=in:st={ta:.2f}:d=0.35:alpha=1,fade=t=out:st={tz - 0.3:.2f}:d=0.3:alpha=1[c{k}]")
            y = f"{box['y']}+(1-min(1,(t-{ta:.2f})/0.35))*40" if True else box["y"]
            fc.append(f"{cur}[c{k}]overlay=x={box['x']}:y='{y}':enable='between(t,{ta:.2f},{tz:.2f})'[v{k}]")
            cur = f"[v{k}]"
            k += 1
        if sh.get("mark_png") and not sh.get("title_png"):
            c = sh["card"]
            ta = sh["t0"] + max(1.1, line_times(sh)[c.get("mark_at", 1)][0] + c.get("mark_delay", 0.3))
            tz = sh["t0"] + sh["L"] - 0.25
            box = sh["card_box"]
            inputs += ["-loop", "1", "-t", f"{total:.3f}", "-i", sh["mark_png"]]
            fc.append(f"[{k}:v]format=rgba,fade=t=in:st={ta:.2f}:d=0.4:alpha=1,fade=t=out:st={tz - 0.3:.2f}:d=0.3:alpha=1[c{k}]")
            fc.append(f"{cur}[c{k}]overlay=x={box['x']}:y={box['y']}:enable='between(t,{ta:.2f},{tz:.2f})'[v{k}]")
            cur = f"[v{k}]"
            k += 1
    fc.append(f"{cur}ass={ass}:fontsdir={FONTS},fade=t=in:st=0:d=0.5,fade=t=out:st={total - 0.8:.2f}:d=0.8[vout]")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    ff([*inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "1:a", "-t", f"{total:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out_path])
    print(f"  ✔ {out_path}  {probe_dur(out_path):.1f}s")


def _ts(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def line_times(sh):
    """把 ASR 片段按顺序对到台词上；对不上就按字数比例分配说话区间。"""
    segs = sh.get("asr") or []
    n = len(sh["lines"])
    if not segs:
        return [(sh["L"] * i / n, sh["L"] * (i + 1) / n) for i in range(n)]
    a0, a1 = segs[0]["start"], min(segs[-1]["end"], sh.get("Lv", sh["L"]))
    lens = [max(1, len(PUNCT.sub("", s))) for s in sh["spoken"]]
    if len(segs) == n:
        return [(s["start"], min(s["end"], sh.get("Lv", sh["L"]))) for s in segs]
    out, acc, tot = [], 0, sum(lens)
    for L in lens:
        out.append((a0 + (a1 - a0) * acc / tot, a0 + (a1 - a0) * (acc + L) / tot))
        acc += L
    return out


def _wrap(text, first, n=14):
    """CJK 无空格 libass 不会自动换行：每行 ≤n 字（首行扣掉名字前缀），优先在该行最后一个标点后断，标点不放行首。"""
    P = "，。！？；、…”）"
    out, lim = [], n - first
    while len(text) > lim:
        cut = max((i + 1 for i in range(int(lim * 0.25), lim) if text[i] in P and text[i + 1:i + 2] not in P), default=lim)
        while cut < len(text) and text[cut] in P:
            cut += 1
        out.append(text[:cut]); text, lim = text[cut:], n
    if text:
        if out and len(text.rstrip("，。！？；、…”）")) <= 2:
            out[-1] += text  # 不让一两个字单独成行
        else:
            out.append(text)
    return "\\N".join(out)


def write_ass(shots, path):
    col = {"柚": "&H0040D8FF", "墨": "&H00FFD08A"}  # BGR：柚=暖黄 墨=浅蓝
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
Style: Sub,LXGW WenKai,64,&H00FFFFFF,&H00FFFFFF,&H00202020,&H90000000,1,0,0,0,100,100,2,0,1,5,2,2,60,60,230,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    spans = []
    for sh in shots:
        for (w, text), (a, z) in zip(sh["lines"], line_times(sh)):
            spans.append([sh["t0"] + a - 0.1, sh["t0"] + z + 0.25, w, text])
    for cur, nxt in zip(spans, spans[1:]):  # 前后句不重叠，避免两条字幕同时出现
        cur[1] = min(cur[1], nxt[0] - 0.02)
    ev = []
    for a, z, w, text in spans:
        name = CAST["names"][w]
        ev.append(f"Dialogue: 0,{_ts(a)},{_ts(z)},Sub,,0,0,0,,"
                  f"{{\\c{col[w]}}}{name}：{{\\c&H00FFFFFF&}}{_wrap(text, len(name) + 1)}")
    for sh in shots:  # 练习定格：倒计时
        hold = float(sh.get("hold", 0))
        if hold:
            a0 = sh["t0"] + sh["Lv"]
            ev.append(f"Dialogue: 1,{_ts(a0)},{_ts(a0 + hold - 0.2)},Think,,0,0,0,,{{\\pos(540,1790)\\fad(200,150)}}暂停一下，想一想")
            n = int(round(hold))
            for k in range(n):
                ev.append(f"Dialogue: 1,{_ts(a0 + k * hold / n)},{_ts(a0 + (k + 1) * hold / n - 0.05)},Cnt,,0,0,0,,"
                          f"{{\\pos(540,1590)\\fscx130\\fscy130\\t(0,250,\\fscx100\\fscy100)}}{n - k}")
    open(path, "w", encoding="utf-8").write(head + "\n".join(ev) + "\n")


def contact(shots, key, out):
    files = [sh[key] for sh in shots if sh.get(key)]
    subprocess.run([sys.executable, os.path.join(ENGINE, "contact.py"), out, *files, "--cols", "5", "--w", "300"], check=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kdir")
    ap.add_argument("--ep", type=int, default=1)
    ap.add_argument("--images", action="store_true")
    ap.add_argument("--gen-only", action="store_true")
    ap.add_argument("--regen", default="")
    ap.add_argument("--regen-video", default="")
    a = ap.parse_args()
    kdir = os.path.abspath(a.kdir)
    cfg = load(kdir, a.ep)
    shots = cfg["shots"]
    link = os.path.join(kdir, ".cache", "kp3d")
    if not os.path.exists(link):
        tgt = os.path.join("/root/data/disk/gv-build/知识点3d", os.path.relpath(kdir, os.path.join(ROOT, "knowledge")))
        os.makedirs(tgt, exist_ok=True)
        os.makedirs(os.path.dirname(link), exist_ok=True)
        os.symlink(tgt, link)
    gdir = os.path.join(link, "gen")
    work = os.path.join(link, f"ep{a.ep}")
    os.makedirs(work, exist_ok=True)
    regen = set(filter(None, a.regen.split(",")))
    regen_v = regen | set(filter(None, a.regen_video.split(",")))
    cast_ok()
    print(f"  {len(shots)} 个镜头，首帧图 …")
    gen_images(gdir, shots, regen)
    if a.images:
        print("  ✔", contact(shots, "img", os.path.join(work, "contact_images.png")))
        return
    print("  视频 …（每个约 4 分钟，排队会自动重试）")
    # build_ai.gen_videos 把结果放在 <dir>/.cache/gen：这里传入 link 的上一级结构
    vroot = os.path.join(link, "v")
    os.makedirs(os.path.join(vroot, ".cache"), exist_ok=True)
    if not os.path.exists(os.path.join(vroot, ".cache", "gen")):
        os.symlink(gdir, os.path.join(vroot, ".cache", "gen"))
    build_ai.gen_videos(vroot, shots, regen=regen_v, wait_quota=True)
    missing = [sh["id"] for sh in shots if not sh.get("video")]
    if missing:
        raise SystemExit(f"这些镜头视频没生成：{missing}")
    asr(shots)
    for sh in shots:
        flag = "" if sh["score"] >= 0.6 else "   ← 台词可能不对，考虑 --regen-video"
        print(f"  {sh['id']:16s} 台词吻合度 {sh['score']:.2f}{flag}")
    for sh in shots:
        f = sh["video"]
        mid = f + ".mid.png"
        if not os.path.exists(mid):
            ff(["-ss", "2.5", "-i", f, "-frames:v", "1", mid])
        sh["mid"] = mid
    print("  ✔", contact(shots, "mid", os.path.join(work, "contact_videos.png")))
    if a.gen_only:
        return
    render_cards(cfg, os.path.join(work, "cards"))
    rel = os.path.relpath(os.path.dirname(kdir), os.path.join(ROOT, "knowledge"))
    out = os.path.join(ROOT, "output", "知识点", rel, f"{os.path.basename(kdir)}_{a.ep}{cfg['ep_title']}_3D竖屏.mp4")
    assemble(kdir, cfg, work, out)
    # 不再做封面（用户 2026-12-03：以后只要视频，不要封面；需要时可手动 engine/kp3d/cover.py）
    print("  ✔", out)


if __name__ == "__main__":
    main()
