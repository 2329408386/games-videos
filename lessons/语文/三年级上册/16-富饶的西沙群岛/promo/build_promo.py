"""公开课《富饶的西沙群岛》导入视频（30 秒竖屏）：课文 AI 实景镜头 + 西沙导游邀请三年级6班当小小代言人。
python3 lessons/语文/三年级上册/16-富饶的西沙群岛/promo/build_promo.py <导游视频.mp4>
"""
import glob, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../../../.."))
sys.path.insert(0, os.path.join(ROOT, "engine/kp3d")); sys.path.insert(0, os.path.join(ROOT, "engine"))
import build_kp3d as K  # noqa: E402
import audio  # noqa: E402

G = os.path.join(HERE, "../.cache/gen/")
XF = 0.5
# (镜头, 起点秒, 时长, 字幕——逐字取自课文)
SCENES = [("01_title_10f8a1957928", 0.8, 3.0, "那里风景优美，物产丰富"),
          ("04_colors_8ddc0397c6bd", 1.0, 3.0, "海水五光十色，瑰丽无比"),
          ("07_coral_flower_cbeb9c3f231f", 0.8, 2.6, "各种各样的珊瑚"),
          ("10_lobster_e50e5f64d4eb", 1.0, 2.6, "大龙虾全身披甲"),
          ("12_striped_a86081cbcb55", 0.6, 2.6, "鱼成群结队"),
          ("17_half_fish_240f9e6d9a09", 1.0, 2.6, "一半是水，一半是鱼"),
          ("19_forest_birds_a05268052914", 0.8, 2.6, "西沙群岛也是鸟的天下"),
          ("20_eggs_bad76b1ea93d", 0.5, 2.6, "遍地都是鸟蛋")]
SAY = ["三年级6班的同学们，你们好！", "西沙群岛正在招募小小代言人，", "欢迎你们来参加！"]
TEXT = open(os.path.join(HERE, "../text.txt"), encoding="utf-8").read()
for *_, c in SCENES:
    for part in c.split("，"):
        assert part in TEXT, part


def ts(t):
    t = max(0, t); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def main(guide):
    work = "/root/data/disk/gv-build/promo_xisha"; os.makedirs(work, exist_ok=True)
    gdur = K.probe_dur(guide)
    clips = [(glob.glob(G + n + "*.mp4")[0], s, d) for n, s, d, _ in SCENES] + [(guide, 0.0, gdur)]
    vf, af, inputs = [], [], []
    for i, (p, s, d) in enumerate(clips):
        inputs += ["-ss", f"{s}", "-t", f"{d}", "-i", p]
        vf.append(f"[{i}:v]fps={K.FPS},scale={K.W}:{K.H}:force_original_aspect_ratio=increase:flags=lanczos,"
                  f"crop={K.W}:{K.H},setsar=1,format=yuv420p,settb=AVTB[v{i}]")
        last = i == len(clips) - 1
        af.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={0 if last else 0.55}[a{i}]")
    # 镜头起点（xfade 每次重叠 XF 秒）
    starts, t = [], 0.0
    for p, s, d in clips:
        starts.append(t); t += d - XF
    total = round(starts[-1] + gdur, 3)
    cur, acur = "[v0]", "[a0]"
    for i in range(1, len(clips)):
        off = starts[i]
        vf.append(f"{cur}[v{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]"); cur = f"[x{i}]"
        af.append(f"{acur}[a{i}]acrossfade=d={XF}[y{i}]"); acur = f"[y{i}]"
    body = os.path.join(work, "body.mkv")
    K.ff([*inputs, "-filter_complex", ";".join(vf + af), "-map", cur, "-map", acur,
          "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "pcm_s16le", body])
    # 导游原声（对白）+ 实景环境声 + BGM（说话时自动压低）
    voice = os.path.join(work, "voice.wav")
    K.ff(["-i", guide, "-vn", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(audio.SR), "-ac", "1", voice])
    ambw = os.path.join(work, "amb.wav")
    K.ff(["-i", body, "-vn", "-ar", str(audio.SR), "-ac", "2", ambw])
    stereo = audio.mix(total, [(starts[-1], voice)], [], 0.22, "folk")
    mixw = os.path.join(work, "mix.wav"); audio.write_wav(mixw, stereo)
    # 字幕：ASR 取导游说话时间
    sh = {"video": guide, "spoken": ["三年级六班的同学们，你们好！西沙群岛正在招募小小代言人，欢迎你们来参加！"], "id": "guide"}
    K.asr([sh])
    segs = json.load(open(guide + ".asr.json"))
    print("ASR:", "".join(s["text"] for s in segs))
    s0 = segs[0]["start"] if segs else 0.5
    s1 = segs[-1]["end"] if segs else gdur - 2
    n = sum(len(x) for x in SAY); t0 = starts[-1] + s0; span = s1 - s0
    ass = os.path.join(work, "sub.ass")
    font = "LXGW WenKai"
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {K.W}", f"PlayResY: {K.H}", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         f"Style: Cap,{font},82,&H00FFFFFF,&H00FFFFFF,&H00402000,&H80000000,1,0,0,0,100,100,4,0,1,5,2,2,60,60,330,1",
         f"Style: Say,{font},74,&H0000E6FF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,2,0,1,5,2,2,60,60,300,1",
         f"Style: Tag,{font},50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90804000,1,0,0,0,100,100,2,0,3,14,0,7,70,60,260,1",
         f"Style: Big,{font},112,&H0040D8FF,&H00FFFFFF,&H00002850,&H00000000,1,0,0,0,100,100,6,0,1,8,4,8,40,40,250,1",
         f"Style: Sub2,{font},66,&H00FFFFFF,&H00FFFFFF,&H00002850,&H00000000,1,0,0,0,100,100,3,0,1,6,3,8,40,40,400,1",
         "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for i, (_, _, d, c) in enumerate(SCENES):
        a = starts[i] + (0.35 if i else 0.6); b = starts[i] + d - XF - 0.05
        L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\fad(250,200)}}{c}")
    acc = 0
    for x in SAY:
        a = t0 + span * acc / n; acc += len(x); b = t0 + span * acc / n + 0.15
        L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Say,,0,0,0,,{x}")
    g = starts[-1]
    L.append(f"Dialogue: 0,{ts(g + 0.6)},{ts(g + 4.2)},Tag,,0,0,0,,{{\\fad(300,300)}}西沙群岛 · 导游")
    e0 = max(t0 + span + 0.2, total - 3.2)
    L.append(f"Dialogue: 1,{ts(e0)},{ts(total)},Big,,0,0,0,,{{\\fad(400,0)\\t(0,400,\\fscx108\\fscy108)\\t(400,700,\\fscx100\\fscy100)}}小小代言人招募令")
    L.append(f"Dialogue: 1,{ts(e0 + 0.5)},{ts(total)},Sub2,,0,0,0,,{{\\fad(400,0)}}诚邀 三年级6班 的你！")
    open(ass, "w", encoding="utf-8").write("\n".join(L) + "\n")
    out = os.path.join(ROOT, "output/语文/三年级上册/公开课导入_富饶的西沙群岛_招募代言人_竖屏.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    K.ff(["-i", body, "-i", mixw, "-filter_complex",
          f"[0:a]volume=1.0[amb];[1:a][amb]amix=inputs=2:normalize=0:duration=first[aout];"
          f"[0:v]ass={ass}:fontsdir={K.FONTS},fade=t=in:st=0:d=0.6,fade=t=out:st={total - 0.6:.2f}:d=0.6[vout]",
          "-map", "[vout]", "-map", "[aout]", "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
          "-pix_fmt", "yuv420p", "-r", str(K.FPS), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
    print(out, K.probe_dur(out))


if __name__ == "__main__":
    main(sys.argv[1])
