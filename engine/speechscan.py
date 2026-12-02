"""检测 AI 视频自带音轨里的人声（视频模型偶尔会生成英文台词/喊叫），结果写到 <clip>.speech.json。
用仓库根目录 .venv-asr 里的 faster-whisper 运行（build_ai.py 自动调用）：
    .venv-asr/bin/python engine/speechscan.py <clip.mp4> ...
输出 {"speech": [[start, end], ...], "text": "..."}（秒，原片时间轴）。"""
import json
import os
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel

FFMPEG = sys.argv[1]
clips = [c for c in sys.argv[2:] if not os.path.exists(c + ".speech.json")]
if clips:
    model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
for c in clips:
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", c, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    spans, text = [], []
    if len(a) > 1600:
        segs, _ = model.transcribe(a, beam_size=1, vad_filter=True, condition_on_previous_text=False)
        for s in segs:
            if s.text.strip():
                spans.append([round(s.start, 2), round(s.end, 2)])
                text.append(s.text.strip())
    json.dump({"speech": spans, "text": " ".join(text)}, open(c + ".speech.json", "w"), ensure_ascii=False)
    print(f"  人声检测 {os.path.basename(c)[:30]}: {' '.join(text)[:60] or '无'}", flush=True)
