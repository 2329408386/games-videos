"""用 .venv-asr 的 faster-whisper 给一段已知文本的配音打逐字时间戳（TTS 不返回时间戳时用）。
用法：.venv-asr/bin/python engine/align_asr.py <ffmpeg> <音频> <原文>  → 最后一行输出 JSON [{text,i(原文下标),start,end}]（只含对上的字）"""
import difflib
import json
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel

PUNCT = set("，。！？；：、…—“”‘’《》（）,.!?;:\"'· \n")
ffmpeg, path, text = sys.argv[1:4]
raw = subprocess.run([ffmpeg, "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True).stdout
a = np.frombuffer(raw, np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
pos = [i for i, c in enumerate(text) if c not in PUNCT]  # 非标点字在原文里的下标
want = [text[i] for i in pos]


def run(prompt):
    segs, _ = m.transcribe(a, language="zh", initial_prompt=prompt, word_timestamps=True, vad_filter=False)
    got = []  # (字, 起, 止)：一个词多个字时按字数均分
    for s in segs:
        for w in s.words or []:
            cs = [c for c in w.word.strip() if c not in PUNCT]
            for k, c in enumerate(cs):
                d = (w.end - w.start) / max(len(cs), 1)
                got.append((c, w.start + d * k, w.start + d * (k + 1)))
    sm = difflib.SequenceMatcher(None, "".join(c for c, _, _ in got), "".join(want), autojunk=False)
    out = []
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            c, st, en = got[i + k]
            out.append({"text": c, "i": pos[j + k], "start": round(st, 3), "end": round(en, 3)})
    return out


out = run(text)
if len(out) < 0.75 * len(want):  # 把原文当提示词时 whisper 偶尔整段不出字（2026-12-07 三上毫米 03_zoom），去掉提示再转一次取好的
    out2 = run(None)
    if len(out2) > len(out):
        out = out2
print(json.dumps(out, ensure_ascii=False))
