"""逐句 TTS 合成 + 词级时间戳 → 每个字的发音时刻。带缓存（文本/音色/语速不变就不重新合成）。
后端按音色名自动选：zh-CN-xxxNeural → edge-tts；其他（如 zh_female_xxx_uranus_bigtts、S_xxx 复刻音色）→ 豆包语音。
豆包凭据写在仓库根 .env：DOUBAO_TTS_API_KEY（新版控制台 API Key），或旧版 DOUBAO_TTS_APP_ID + DOUBAO_TTS_ACCESS_KEY。
千问 Qwen-Audio-TTS：音色名 qwen:<模型>:<音色>（如 qwen:qwen-audio-3.1-tts-plus:longanlingxin_v3.1）；
  模型名含 next 时第三段是声音描述 text_prompt（声音设计，如“七岁小女孩，甜美活泼”）。key 在 .env 的 QWEN_TTS_API_KEY。
  plus 返回逐字时间戳；next 不返回，用 .venv-asr 的 faster-whisper 对齐（engine/align_asr.py）。
  dashscope.aliyuncs.com 走代理会 SSL EOF：.env 的 AGNES_DIRECT_HOSTS 加了 aliyuncs.com，借 agnes 的直连补丁。"""
import asyncio
import base64
import hashlib
import json
import os
import re
import subprocess
import uuid

import edge_tts
import imageio_ffmpeg

from textutil import PUNCT

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000


async def _synth(text, voice, rate, pitch, mp3_path):
    words = []
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    with open(mp3_path, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"text": ch["text"], "start": ch["offset"] / 1e7,
                              "end": (ch["offset"] + ch["duration"]) / 1e7})
    return words


def _env():
    env = dict(os.environ)
    f = os.path.join(os.path.dirname(__file__), "..", ".env")
    if os.path.exists(f):
        for ln in open(f):
            if "=" in ln and not ln.lstrip().startswith("#"):
                k, v = ln.split("=", 1)
                env.setdefault(k.strip(), v.strip())
    return env


def is_doubao(voice):
    return not voice.startswith(("zh-CN-", "qwen:"))


def is_qwen(voice):
    return voice.startswith("qwen:")


def _synth_qwen(text, voice, rate, pitch, mp3_path, ctx=None):
    """千问 SSE 流式合成：音频是 base64 分块；plus 的逐字时间戳在 output.sentence.words（毫秒，绝对时间，事件间重复）。"""
    import urllib.request
    import agnes  # noqa: F401  导入即启用直连补丁（aliyuncs.com 不走代理）
    env = _env()
    _, model, spec = voice.split(":", 2)
    sr = int(re.sub(r"[^-\d]", "", rate or "0") or 0)
    inp = {"text": text, "format": "mp3", "sample_rate": 24000, "word_timestamp_enabled": True}
    if "next" in model:  # 声音设计模型：台词要写进 text_prompt，否则它会自己编内容；input.text 会被忽略
        inp = {"text_prompt": f"{spec}。{('语气：' + ctx.rstrip('。') + '。') if ctx else ''}请一字不差地只说这句台词：“{text}”"}
        ctx = None
    else:
        inp["voice"] = spec
        if sr:
            inp["rate"] = round(max(0.5, min(2.0, 1 + sr / 100)), 3)
    if ctx:
        inp["instruction"] = ctx
    req = urllib.request.Request(
        env.get("QWEN_TTS_BASE", "https://dashscope.aliyuncs.com") + "/api/v1/services/audio/tts/SpeechSynthesizer",
        method="POST", data=json.dumps({"model": model, "input": inp}, ensure_ascii=False).encode(),
        headers={"Authorization": "Bearer " + env["QWEN_TTS_API_KEY"], "Content-Type": "application/json",
                 "X-DashScope-SSE": "enable"})
    try:
        body = urllib.request.urlopen(req, timeout=180).read().decode()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"千问 TTS HTTP {e.code}: {e.read().decode()[:300]}")
    audio, ws = b"", {}
    for ln in body.splitlines():
        if not ln.startswith("data:"):
            continue
        d = json.loads(ln[5:])
        if d.get("code"):
            raise RuntimeError(f"千问 TTS 错误 {d['code']}: {d.get('message')}")
        o = d.get("output") or {}
        if (o.get("audio") or {}).get("data"):
            audio += base64.b64decode(o["audio"]["data"])
        sent = o.get("sentence") or {}
        for w in sent.get("words") or []:
            ws[(sent.get("index", 0), w["begin_index"])] = {"text": w["text"], "start": w["begin_time"] / 1000,
                                                           "end": w["end_time"] / 1000}
    if not audio:
        raise RuntimeError("千问 TTS 没有返回音频")
    open(mp3_path, "wb").write(audio)
    words = [ws[k] for k in sorted(ws)]
    for w in words:  # “哦！”这类带标点的词：去掉标点，免得 char_times 对不上原文
        w["text"] = "".join(c for c in w["text"] if not is_punct(c)) or w["text"]
    n = sum(1 for c in text if not is_punct(c))
    if sum(len(w["text"]) for w in words) >= 0.6 * n:
        return words
    words = _align_asr(text, mp3_path)
    if len(words) < 0.75 * n:  # next 偶尔自由发挥/漏字：抛错让 synth 重试
        raise RuntimeError(f"千问 TTS 台词不完整（对上 {len(words)}/{n} 字）")
    return words


def _align_asr(text, mp3_path):
    """接口不给时间戳时：faster-whisper 逐字时间戳，按字序列对齐到原文，只返回对上的字。"""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {k: v for k, v in os.environ.items() if k.lower() != "all_proxy"}
    env["HF_HUB_OFFLINE"] = "1"
    r = subprocess.run([os.path.join(root, ".venv-asr", "bin", "python"), os.path.join(root, "engine", "align_asr.py"),
                        FFMPEG, mp3_path, text], capture_output=True, text=True, env=env)
    if r.returncode:
        raise RuntimeError("ASR 对齐失败: " + r.stderr[-800:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def _synth_doubao(text, voice, rate, pitch, mp3_path, ctx=None):
    """豆包语音 v3 单向流式 HTTP。rate "-25%" → speech_rate -25（范围 -50~100，-50=0.5 倍速）；pitch 忽略。
    ctx：语气/情感指令（豆包 2.0 的 additions.context_texts），如"用害怕、发抖的语气说"，不会被读出来。"""
    import requests
    env = _env()
    res = "seed-icl-2.0" if voice.startswith("S_") else env.get("DOUBAO_TTS_RESOURCE", "seed-tts-2.0")
    h = {"X-Api-Resource-Id": res, "X-Api-Request-Id": str(uuid.uuid4()), "Content-Type": "application/json"}
    if env.get("DOUBAO_TTS_APP_ID"):
        h["X-Api-App-Id"] = env["DOUBAO_TTS_APP_ID"]
        h["X-Api-Access-Key"] = env["DOUBAO_TTS_ACCESS_KEY"]
    else:
        h["X-Api-Key"] = env["DOUBAO_TTS_API_KEY"]
    sr = int(re.sub(r"[^-\d]", "", rate or "0") or 0)
    body = {"user": {"uid": "gv"}, "req_params": {
        "text": text, "speaker": voice,
        "audio_params": {"format": "mp3", "sample_rate": 24000, "speech_rate": max(-50, min(100, sr)),
                         "enable_subtitle": True},  # 逐字时间戳（秒），在 sentence.words 里
        "additions": json.dumps({"disable_markdown_filter": True, **({"context_texts": [ctx]} if ctx else {})},
                                ensure_ascii=False)}}
    r = requests.post("https://openspeech.bytedance.com/api/v3/tts/unidirectional",
                      headers=h, json=body, stream=True, timeout=120)
    audio, words = b"", []
    for line in r.iter_lines():
        if not line:
            continue
        d = json.loads(line)
        code = d.get("code", d.get("header", {}).get("code", 0))
        if code not in (0, 20000000):
            raise RuntimeError(f"豆包 TTS 错误 {code}: {d.get('message') or d.get('header', {}).get('message')}")
        if d.get("data"):
            audio += base64.b64decode(d["data"])
        sent = d.get("sentence") or {}
        for w in sent.get("words", []):
            st, en = float(w.get("startTime", w.get("start_time", 0))), float(w.get("endTime", w.get("end_time", 0)))
            if st > 100:  # 毫秒 → 秒
                st, en = st / 1000, en / 1000
            words.append({"text": w.get("word", w.get("text", "")), "start": st, "end": en})
    if not audio:
        raise RuntimeError(f"豆包 TTS 没有返回音频（HTTP {r.status_code}）")
    open(mp3_path, "wb").write(audio)
    return words


def audio_duration(path):
    """解码成 wav 并返回 (wav路径, 时长秒)。"""
    wav = path.rsplit(".", 1)[0] + ".wav"
    if not os.path.exists(wav):
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), wav], check=True)
    size = os.path.getsize(wav) - 44
    return wav, size / 2 / SR


def char_times(text, words, total):
    """给句子里每个字符一个发音起始时刻；标点取前一个字的结束时刻。"""
    times = [None] * len(text)
    pos = 0
    for w in words:
        wt = w["text"]
        idx = text.find(wt, pos)
        if idx < 0:
            continue
        n = len(wt)
        for k in range(n):
            times[idx + k] = w["start"] + (w["end"] - w["start"]) * k / max(n, 1)
        pos = idx + n
    last = 0.0
    for i, c in enumerate(text):
        if times[i] is None:
            times[i] = last
        else:
            last = times[i]
    # 标点：紧跟前一个字之后
    return [round(t, 3) for t in times]


def synth(text, voice, rate, pitch, cache_dir, retries=4, ctx=None):
    os.makedirs(cache_dir, exist_ok=True)
    ctx = ctx if (ctx and (is_doubao(voice) or is_qwen(voice))) else None  # 语气指令：豆包、千问支持
    key = hashlib.md5((f"{text}|{voice}|{rate}|{pitch}" + (f"|{ctx}" if ctx else "")).encode()).hexdigest()[:16]
    mp3 = os.path.join(cache_dir, key + ".mp3")
    meta = os.path.join(cache_dir, key + ".json")
    if not (os.path.exists(mp3) and os.path.exists(meta)):
        spoken = text.strip()
        if is_doubao(voice):  # 句内换行会让豆包的逐字时间戳挤成一团：标点后的换行去掉，其余换成全角空格
            spoken = re.sub(r"(?<=[，。！？；：、”…])\n", "", spoken).replace("\n", "　")
        if not any(not is_punct(c) for c in spoken):  # 只有标点（如单独成段的“……”）：TTS 读不出，给一段停顿
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono",
                            "-t", "1.2", "-q:a", "9", mp3], check=True)
            json.dump([], open(meta, "w"))
        else:
            for attempt in range(retries):
                try:
                    if is_qwen(voice):
                        words = _synth_qwen(spoken, voice, rate, pitch, mp3, ctx)
                    elif is_doubao(voice):
                        words = _synth_doubao(spoken, voice, rate, pitch, mp3, ctx)
                    else:
                        words = asyncio.run(_synth(spoken, voice, rate, pitch, mp3))
                    break
                except Exception as e:  # 网络抖动重试
                    if attempt == retries - 1:
                        raise
                    print("  TTS 重试:", e)
            json.dump(words, open(meta, "w"), ensure_ascii=False)
    words = json.load(open(meta))
    wav, dur = audio_duration(mp3)
    return {"wav": wav, "duration": round(dur, 3), "words": words,
            "chars": char_times(text, words, dur)}


def is_punct(c):
    return c in PUNCT or c.isspace()
