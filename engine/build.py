"""一键出片：python3 engine/build.py <课目录> [--only landscape|portrait] [--preview] [--fps 30]

步骤：读 text.txt → 切句 → 逐句 TTS → 排时间轴（timing.json）→ 原文逐字校验
     → 混音（配音+BGM+音效）→ 渲染横屏/竖屏 → 合成 mp4 到 output/
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from textutil import read_lesson, split_sentences, split_display, norm  # noqa: E402
import tts  # noqa: E402


def build_timing(lesson_dir):
    # 中间产物已被 push_cache.sh 移到 NAS：直接跑会重新合成配音、重新花钱生成镜头
    if os.path.exists(os.path.join(lesson_dir, ".cache", ".nas", "offloaded")):
        sys.exit(f"{lesson_dir} 的 .cache 已移到 NAS，先运行 engine/pull_cache.sh {lesson_dir}")
    L = read_lesson(os.path.join(lesson_dir, "text.txt"))
    cfg = json.load(open(os.path.join(lesson_dir, "script.json"), encoding="utf-8"))
    tm = cfg["timing"]
    cache = os.path.join(lesson_dir, ".cache", "tts")
    voice, rate, pitch = cfg["voice"], cfg.get("rate", "+0%"), cfg.get("pitch", "+0Hz")
    maxc = cfg.get("subtitle_max_chars", 16)
    extra = {int(k): v for k, v in tm.get("extra_pause_before", {}).items()}

    items, t = [], tm["intro"]
    if cfg.get("read_title", True):
        r = tts.synth(L["title"], voice, cfg.get("title_rate", rate), pitch, cache,
                      ctx=cfg.get("title_context", cfg.get("context")))
        items.append({"kind": "title", "text": L["title"], "start": t, "end": t + r["duration"],
                      "wav": r["wav"], "chars": [t + c for c in r["chars"]]})
        t += r["duration"] + 0.4
        if cfg.get("read_author") and L["author"]:
            r = tts.synth(L["author"], voice, rate, pitch, cache, ctx=cfg.get("context"))
            items.append({"kind": "author", "text": L["author"], "start": t, "end": t + r["duration"],
                          "wav": r["wav"], "chars": [t + c for c in r["chars"]]})
            t += r["duration"]
        t += tm["after_title"]

    si = 0
    qstate = {"depth": 0, "idx": 0, "role": None}
    for pi, para in enumerate(L["paragraphs"]):
        sents = split_sentences(para)
        for k, s in enumerate(sents):
            t += extra.get(si, 0)
            print(f"  TTS s{si}: {s.strip()}")
            qstate["si"] = si
            qstate["para_first"] = k == 0
            # 只改读音、不改字幕：把多音字换成同音字送去合成（必须等长，逐字时间才能对齐）
            say = s
            for a, b in cfg.get("tts_replace", {}).items():
                assert len(a) == len(b), f"tts_replace 必须等长：{a}->{b}"
                say = say.replace(a, b)
            if cfg.get("recite"):
                r = recite_synth(s, say, cfg, cache, qstate)
            else:
                r = synth_roles(s, say, cfg, qstate, cache)
            chars = [round(t + c, 3) for c in r["chars"]]
            lines, off = [], 0
            for ln in split_display(s, maxc):
                a = chars[off]
                lines.append({"text": ln, "offset": off, "start": a})
                off += len(ln)
            for j, ln in enumerate(lines):
                ln["end"] = lines[j + 1]["start"] if j + 1 < len(lines) else t + r["duration"]
            items.append({"kind": "sent", "idx": si, "para": pi, "text": s, "start": round(t, 3),
                          "end": round(t + r["duration"], 3), "wav": r["wav"], "chars": chars,
                          "lines": lines})
            t += r["duration"]
            last_in_para = k == len(sents) - 1
            t += tm["gap_paragraph"] if last_in_para else tm["gap_sentence"]
            si += 1
    total = round(t + tm["outro"], 3)

    # ---- 原文逐字校验：字幕行拼接 == 句子 == 原文 ----
    body = "".join(L["paragraphs"])
    sent_text = "".join(it["text"] for it in items if it["kind"] == "sent")
    line_text = "".join(ln["text"] for it in items if it["kind"] == "sent" for ln in it["lines"])
    assert norm(sent_text) == norm(body), "配音文本与原文不一致！"
    assert norm(line_text) == norm(body), "字幕文本与原文不一致！"
    print(f"  ✔ 原文校验通过：{len(norm(body))} 字（含标点），{si} 句")

    timing = {"title": L["title"], "author": L["author"], "subject": cfg["subject"],
              "edition": cfg.get("edition", ""), "volume": cfg["volume"],
              "lesson_no": cfg.get("lesson_no"), "lesson_label": cfg.get("lesson_label"), "unit": cfg.get("unit", ""),
              "duration": total, "items": items}
    json.dump(timing, open(os.path.join(lesson_dir, "timing.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return timing, cfg


def _speakers(s, cfg, st):
    """按 script.json 的 quotes（每个外层“…”依次对应的角色名，null=旁白）给句中每个字标说话人。
    st 跨句保存引号状态（一段引语可能跨好几句）。"""
    quotes = cfg.get("quotes", [])
    out = []
    for i, c in enumerate(s):
        if c == "“" and i == 0 and st["depth"] > 0 and st.get("para_first"):
            # 跨段引语：新段开头的“只是续引，前一段没有收尾的”（如《池子与河流》，2026-11-26）
            out.append(st["role"])
            continue
        if c == "“":
            if st["depth"] == 0:
                st["idx"] += 1
                q = st["idx"] - 1
                qv = quotes[q] if q < len(quotes) else None
                if isinstance(qv, dict):  # {"role":..., "context":..., "rate":...}：单句台词的语气
                    key = f"{qv.get('role')}#{q}"
                    st.setdefault("qmap", {})[key] = qv
                    qv = key
                st["role"] = qv
            st["depth"] += 1
            out.append(st["role"])
        elif c == "”" and st["depth"] > 0:
            out.append(st["role"])
            st["depth"] -= 1
            if st["depth"] == 0:
                st["role"] = None
        else:
            out.append(st["role"] if st["depth"] > 0 else None)
    return out


def _voice_cfg(cfg, st, role):
    """说话人 → (voice, rate, pitch, ctx)。role=None 是旁白：script.json 的 voice/rate/context，
    再叠加 sent_style[句序号]；角色：roles[名]（没写的 rate 沿用旁白），quotes 里的对象可再覆盖 context/rate。"""
    voice, rate, pitch = cfg["voice"], cfg.get("rate", "+0%"), cfg.get("pitch", "+0Hz")
    if role is None:
        ss = cfg.get("sent_style", {}).get(str(st.get("si")), {})
        return (ss.get("voice", voice), ss.get("rate", rate), pitch, ss.get("context", cfg.get("context")))
    q = (st.get("qmap") or {}).get(role)
    name = q.get("role") if q else role
    rc = (cfg.get("roles") or {}).get(name, {})
    q = q or {}
    return (q.get("voice", rc.get("voice", voice)), q.get("rate", rc.get("rate", rate)),
            rc.get("pitch", pitch), q.get("context", rc.get("context")))


def _known_role(cfg, st, x):
    if x is None:
        return False
    q = (st.get("qmap") or {}).get(x)
    return (q.get("role") if q else x) in (cfg.get("roles") or {})


def synth_roles(s, say, cfg, st, cache):
    """逐句配音；有 roles/quotes 时，引号里的台词用角色音色，其余用旁白音色，拼成一个 wav。
    返回结构同 tts.synth（chars 与原句逐字对应）。"""
    voice, rate, pitch = cfg["voice"], cfg.get("rate", "+0%"), cfg.get("pitch", "+0Hz")
    roles = cfg.get("roles", {})
    spk = _speakers(s, cfg, st)
    spk = [x if _known_role(cfg, st, x) else None for x in spk]
    runs = []  # [role, start, end)
    for i, x in enumerate(spk):
        if runs and runs[-1][0] == x:
            runs[-1][2] = i + 1
        else:
            runs.append([x, i, i + 1])
    # 只有标点/空白的片段并入相邻片段（不单独合成）
    merged, pend = [], None
    for r in runs:
        if all(tts.is_punct(c) for c in s[r[1]:r[2]]):
            if merged:
                merged[-1][2] = r[2]
            elif pend is None:
                pend = r[1]
            continue
        if pend is not None:
            r[1], pend = pend, None
        if merged and merged[-1][0] == r[0]:
            merged[-1][2] = r[2]
        else:
            merged.append(r)
    if len(merged) <= 1:
        v, ra, pi_, cx = _voice_cfg(cfg, st, merged[0][0] if merged else None)
        return tts.synth(say, v, ra, pi_, cache, ctx=cx)
    import hashlib
    import wave
    gap = cfg.get("role_gap", 0.12)
    pcm, chars, t, parts = b"", [], 0.0, []
    for k, (role, a, b) in enumerate(merged):
        v, ra, pi_, cx = _voice_cfg(cfg, st, role)
        r = tts.synth(say[a:b], v, ra, pi_, cache, ctx=cx)
        parts.append((v, ra, pi_, say[a:b]) + ((cx,) if cx else ()))
        chars += [round(t + c, 3) for c in r["chars"]]
        with wave.open(r["wav"]) as w:
            sr = w.getframerate()
            data = w.readframes(w.getnframes())
        pcm += data
        t += r["duration"]
        if k + 1 < len(merged):
            pad = int(gap * sr)
            pcm += b"\x00\x00" * pad
            t += pad / sr
    h = hashlib.md5(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()[:12]
    out = os.path.join(cache, f"roles_{h}.wav")
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm)
    print("    🎭 " + " | ".join(f"{((m[0] or '旁白').split('#')[0])}:{s[m[1]:m[2]]}" for m in merged))
    return {"wav": out, "duration": round(t, 3), "chars": chars}


def _read_wav(path):
    import wave
    import numpy as np
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32), w.getframerate()


def _stretch(x, sr, factor, cache, key):
    """保持音高地放慢（atempo），用于诗句句尾拖腔。"""
    import wave
    import numpy as np
    src = os.path.join(cache, f"rc_{key}_in.wav")
    dst = os.path.join(cache, f"rc_{key}_out.wav")
    with wave.open(src, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(np.clip(x, -32768, 32767).astype(np.int16).tobytes())
    import subprocess
    subprocess.run([tts.FFMPEG, "-y", "-loglevel", "error", "-i", src, "-af", f"atempo={factor}", dst], check=True)
    y, _ = _read_wav(dst)
    os.remove(src); os.remove(dst)
    return y


def recite_synth(s, say, cfg, cache, st=None):
    """古诗吟诵：按逗号/句号分成半句，半句之间停顿；五言 2|3、七言 2|2|3 节奏处加小停顿；
    每个半句最后一个字放慢拖长。只改朗读方式，字幕和文字不变。返回结构同 tts.synth。
    recite.style = "poem"（古诗，默认）或 "prose"（文言文：不按五七言切节奏，只在四字短语 2|2 处停）。
    有 roles/quotes 时，引号里的半句用角色音色。"""
    import hashlib
    import wave
    import numpy as np
    rc = cfg.get("recite", {}) if isinstance(cfg.get("recite"), dict) else {}
    voice, rate, pitch = cfg["voice"], cfg.get("rate", "+0%"), cfg.get("pitch", "+0Hz")
    if tts.is_doubao(voice):
        # 豆包自己会处理诗句节奏，再切段插静音反而卡顿：整句直接合成
        return synth_roles(s, say, cfg, st if st is not None else {"depth": 0, "idx": 0, "role": None}, cache)
    half_gap = rc.get("half_pause", 0.55)    # 半句之间
    beat_gap = rc.get("beat_pause", 0.12)    # 节奏停顿
    prose = rc.get("style", "poem") == "prose"
    tail = rc.get("tail_stretch", 0.8 if prose else 0.72)  # 句尾字放慢倍率（越小越拖）
    roles = cfg.get("roles") or {}
    spk = _speakers(s, cfg, st if st is not None else {"depth": 0, "idx": 0, "role": None})
    # 切半句：每段带上它后面的标点
    segs, a = [], 0
    for i, c in enumerate(s):
        if c in "，。？！；、：" or i == len(s) - 1:
            segs.append((a, i + 1)); a = i + 1
    out, chars, t, sr = [], [], 0.0, 48000
    for k, (a, b) in enumerate(segs):
        body = [i for i in range(a, b) if not tts.is_punct(s[i])]
        if not body:
            chars += [round(t, 3)] * (b - a); continue
        rl = spk[body[0]]
        if rl and "#" in str(rl):
            rl = rl.split("#")[0]
        rcf = roles.get(rl, {}) if rl in roles else {}
        v_, ra_, pi_ = rcf.get("voice", voice), rcf.get("rate", rate), rcf.get("pitch", pitch)
        r = tts.synth(say[a:b], v_, ra_, pi_, cache)
        x, sr = _read_wav(r["wav"])
        ct = list(r["chars"])  # 相对本段
        n = len(body)
        ends = tts.is_punct(s[b - 1]) and s[b - 1] not in "》]）"
        poem = ends and (n >= 2 if prose else n in (4, 5, 7))
        cuts = ({4: [2]} if prose else {5: [2], 7: [2, 4], 4: [2]}).get(n, []) if poem else []
        if poem and r.get("words"):
            # edge-tts 对诗句只给整句一个边界：用能量低谷估计每个字的起点
            s0 = min(w["start"] for w in r["words"]); e0 = max(w["end"] for w in r["words"])
            fr = int(0.01 * sr)
            en = np.array([np.sqrt((x[i:i + fr] ** 2).mean() + 1) for i in range(0, len(x) - fr, fr)])
            bnd = [s0]
            for j in range(1, n):
                exp = s0 + (e0 - s0) * j / n
                lo, hi = int((exp - 0.09) / 0.01), int((exp + 0.09) / 0.01)
                lo = max(lo, int(bnd[-1] / 0.01) + 5)
                hi = min(hi, len(en) - 1)
                bnd.append((lo + int(np.argmin(en[lo:hi + 1]))) * 0.01 if hi > lo else exp)
            for j, ci in enumerate(body):
                ct[ci - a] = bnd[j]
            last = bnd[-1]
            for q in range(body[-1] - a + 1, b - a):
                ct[q] = last
        pieces, shifts, prev = [], [0.0] * (b - a), 0
        for j in cuts:
            ci = body[j] - a
            cut = int(ct[ci] * sr)
            pieces.append(x[prev:cut]); prev = cut
            pieces.append(np.zeros(int(beat_gap * sr), np.float32))
            for q in range(ci, b - a):
                shifts[q] += beat_gap
        rest = x[prev:]
        if poem and tail < 1:
            li = body[-1] - a
            ts = int(ct[li] * sr) - prev
            if 0 < ts < len(rest):
                key = hashlib.md5(f"{say[a:b]}|{v_}|{ra_}|{pi_}|{tail}".encode()).hexdigest()[:10]
                st = _stretch(rest[ts:], sr, tail, cache, key)
                ext = (len(st) - (len(rest) - ts)) / sr
                rest = np.concatenate([rest[:ts], st])
                for q in range(li + 1, b - a):
                    shifts[q] += ext
        pieces.append(rest)
        y = np.concatenate(pieces)
        chars += [round(t + ct[q] + shifts[q], 3) for q in range(b - a)]
        out.append(y)
        t += len(y) / sr
        if k + 1 < len(segs):
            out.append(np.zeros(int(half_gap * sr), np.float32)); t += half_gap
    pcm = np.clip(np.concatenate(out), -32768, 32767).astype(np.int16)
    h = hashlib.md5(f"{say}|{voice}|{rate}|{pitch}|{json.dumps(rc, sort_keys=True)}|{json.dumps(roles, sort_keys=True)}|{spk}".encode()).hexdigest()[:12]
    path = os.path.join(cache, f"recite_{h}.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
    return {"wav": path, "duration": round(len(pcm) / sr, 3), "chars": chars}


def word_times(item, word, all_=False):
    out = []
    for m in re.finditer(re.escape(word), item["text"]):
        out.append(item["chars"][m.start()])
        if not all_:
            break
    return out


def build_audio(lesson_dir, timing, cfg, amb=None):
    import audio
    items = timing["items"]
    sents = {it["idx"]: it for it in items if it["kind"] == "sent"}
    title = next((it for it in items if it["kind"] == "title"), None)
    events = []
    for e in cfg.get("sfx", []):
        off = e.get("offset", 0)
        if e.get("at") == "title" and title:
            ts = [title["start"]]
        elif e.get("at") == "end":
            ts = [items[-1]["end"]]
        else:
            ts = word_times(sents[e["s"]], e["word"], e.get("all", False))
            if not ts:
                print("  ! 音效锚点没找到：", e)
        for t in ts:
            events.append((t + off, e["name"], e.get("gain", 1.0), e.get("pan", 0.0)))
    voices = [(it["start"], it["wav"]) for it in items]
    stereo = audio.mix(timing["duration"], voices, events, cfg.get("bgm_volume", 0.5), cfg.get("bgm", "folk"),
                       amb=amb, amb_volume=cfg.get("amb_volume", 0.7))
    path = os.path.join(lesson_dir, ".cache", "mix.wav")
    audio.write_wav(path, stereo)
    print("  ✔ 混音完成", path)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lesson")
    ap.add_argument("--only", choices=["landscape", "portrait"])
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--stills", help="只导出这些时间点的截图，逗号分隔，例如 3,10.5,20")
    ap.add_argument("--range", help="只渲染一段，例如 20-35（预览用）")
    ap.add_argument("--skip-audio", action="store_true")
    a = ap.parse_args()
    lesson_dir = os.path.abspath(a.lesson)
    print("▶ 时间轴 / 配音")
    timing, cfg = build_timing(lesson_dir)
    print(f"  总时长 {timing['duration']:.1f}s")
    import render
    aspects = [a.only] if a.only else ["landscape", "portrait"]
    if a.stills:
        ts = [float(x) for x in a.stills.split(",")]
        for asp in aspects:
            render.stills(lesson_dir, timing, asp, ts)
        return
    wav = None if a.skip_audio else build_audio(lesson_dir, timing, cfg)
    rel = os.path.relpath(lesson_dir, os.path.join(ROOT, "lessons"))
    out_dir = os.path.join(ROOT, "output", os.path.dirname(rel))
    os.makedirs(out_dir, exist_ok=True)
    name = os.path.basename(rel)
    rng = [float(x) for x in a.range.split("-")] if a.range else None
    for asp in aspects:
        suffix = {"landscape": "横屏", "portrait": "竖屏"}[asp]
        out = os.path.join(out_dir, f"{name}_{suffix}{'_预览' if rng else ''}.mp4")
        print(f"▶ 渲染 {suffix} → {out}")
        render.render_video(lesson_dir, timing, asp, out, wav, a.fps, rng)


if __name__ == "__main__":
    main()
