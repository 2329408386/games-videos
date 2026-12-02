"""把 timing.json 写成 ASS 字幕：逐字卡拉 OK（\\kf）、片头课题、片尾。文字只来自课文原文和课题信息。"""
import os

FONT = "LXGW WenKai"


def _ts(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _esc(s):
    return s.replace("\\", "\\\\").replace("{", "｛").replace("}", "｝").replace("\n", "")


def header(w, h):
    portrait = h > w
    sub_size = 70 if portrait else 60
    margin_v = 330 if portrait else 70
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{FONT},{sub_size},&H004CD8FF,&H00F4FAFF,&H00182432,&H78000000,1,0,0,0,100,100,3,0,1,4.5,2.5,2,70,70,{margin_v},1
Style: Title,{FONT},{150 if portrait else 160},&H00F4FCFF,&H00F4FCFF,&H00143C6E,&H64000000,1,0,0,0,100,100,10,0,1,7,4,5,40,40,0,1
Style: Meta,{FONT},{44 if portrait else 46},&H00DCF2FF,&H00DCF2FF,&H00102030,&H64000000,0,0,0,0,100,100,6,0,1,3,2,5,40,40,0,1
Style: Author,{FONT},{60 if portrait else 58},&H00DCF2FF,&H00DCF2FF,&H00102030,&H64000000,0,0,0,0,100,100,10,0,1,3.5,2,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def _karaoke(text, char_times, end):
    """每个字一个 \\kf 段（厘秒），标点并入前一个字。"""
    parts = []
    for i, ch in enumerate(text):
        a = char_times[i]
        b = char_times[i + 1] if i + 1 < len(text) else end
        cs = max(0, round((b - a) * 100))
        parts.append(f"{{\\kf{cs}}}{_esc(ch)}")
    return "".join(parts)


def build_ass(timing, w, h, out_path):
    items = timing["items"]
    portrait = h > w
    cx = w // 2
    lines = [header(w, h)]
    ev = lines.append

    # ---- 片头 ----
    title = next((it for it in items if it["kind"] == "title"), None)
    author = next((it for it in items if it["kind"] == "author"), None)
    first_sent = next(it for it in items if it["kind"] == "sent")
    t_in = 0.6
    t_out = first_sent["start"] - 0.6
    ty = int(h * (0.30 if portrait else 0.42))
    # 课题太长时缩小字号，保证整行在画面内（实测字宽≈0.8×字号+字距10）
    tbase = 150 if portrait else 160
    tfs = min(tbase, int(((w - 100) / max(len(timing["title"]), 1) - 10) / 0.8))
    tfs_tag = f"\\fs{tfs}" if tfs < tbase else ""
    meta = f"{timing.get('edition', '')}{timing['subject']} · {timing['volume']} · {timing.get('lesson_label') or ('第' + str(timing.get('lesson_no', '')) + '课')}"
    ev(f"Dialogue: 1,{_ts(t_in)},{_ts(t_out)},Meta,,0,0,0,,{{\\an5\\pos({cx},{ty - 170})\\fad(600,500)}}{_esc(meta)}")
    if title:
        tt = title["text"]
        # 逐字浮现，跟着课题朗读
        segs = []
        for i, ch in enumerate(tt):
            a = (title["chars"][i] if i < len(title["chars"]) else title["start"]) - 0.15
            ms0 = int((a - t_in) * 1000)
            segs.append(f"{{\\alpha&HFF&\\t({ms0},{ms0 + 350},\\alpha&H00&)}}{_esc(ch)}")
        ev(f"Dialogue: 2,{_ts(t_in)},{_ts(t_out)},Title,,0,0,0,,{{\\an5\\pos({cx},{ty})\\fad(0,600)\\blur0.6{tfs_tag}}}" + "".join(segs))
    if author:
        ev(f"Dialogue: 1,{_ts(author['start'] - 0.2)},{_ts(t_out)},Author,,0,0,0,,{{\\an5\\pos({cx},{ty + 160})\\fad(500,500)}}{_esc(author['text'])}")

    # ---- 正文卡拉 OK ----
    sents = [it for it in items if it["kind"] == "sent"]
    for k, it in enumerate(sents):
        nxt = sents[k + 1]["start"] if k + 1 < len(sents) else timing["duration"]
        for j, ln in enumerate(it["lines"]):
            off = ln["offset"]
            txt = ln["text"].strip()
            lead = len(ln["text"]) - len(ln["text"].lstrip())
            ch = it["chars"][off + lead: off + lead + len(txt)]
            start = ln["start"] - 0.12
            last = j == len(it["lines"]) - 1
            end = min(it["end"] + 0.45, nxt - 0.15) if last else it["lines"][j + 1]["start"] - 0.12
            k_end = it["end"] if last else it["lines"][j + 1]["start"]
            body = _karaoke(txt, ch, k_end)
            fade = "\\fad(120,180)" if last else "\\fad(120,0)"
            # 行太长时按实测字宽（≈0.77×字号+字距）缩小字号，保证不超出画面左右边
            base = 70 if h > w else 60
            fs = min(base, int(((w - 80) / max(len(txt), 1) - 3) / 0.77))
            if fs < base:
                fade += f"\\fs{max(fs, 44)}"
            ev(f"Dialogue: 0,{_ts(start)},{_ts(end)},Sub,,0,0,0,,{{{fade}}}{body}")

    # ---- 片尾 ----
    o0 = sents[-1]["end"] + 1.6
    o1 = timing["duration"]
    if o1 - o0 > 1.5:
        ev(f"Dialogue: 2,{_ts(o0)},{_ts(o1)},Title,,0,0,0,,{{\\an5\\pos({cx},{ty})\\fad(900,900){tfs_tag}}}{_esc(timing['title'])}")
        if timing.get("author"):
            ev(f"Dialogue: 1,{_ts(o0 + 0.4)},{_ts(o1)},Author,,0,0,0,,{{\\an5\\pos({cx},{ty + 160})\\fad(900,900)}}{_esc(timing['author'])}")

    open(out_path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return out_path
