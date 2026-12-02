"""程序化音频：背景音乐（五声音阶，轻柔）+ 音效（铜钟、鸟鸣、闪光、风铃等）+ 配音混音。
全部由 numpy 合成，无版权素材。"""
import numpy as np
import wave

SR = 48000
rng = np.random.default_rng(7)


def read_wav(path):
    with wave.open(path) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(1)
    return data


def write_wav(path, stereo):
    stereo = np.clip(stereo, -1, 1)
    pcm = (stereo * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def env_adsr(n, a, d, s, r):
    a, d, r = int(a * SR), int(d * SR), int(r * SR)
    e = np.ones(n) * s
    a = min(a, n)
    e[:a] = np.linspace(0, 1, a, endpoint=False) if a else e[:a]
    d2 = min(d, max(n - a, 0))
    e[a:a + d2] = np.linspace(1, s, d2, endpoint=False) if d2 else e[a:a + d2]
    if r and n > r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def midi_hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------- 乐器 ----------------
# 全部用加性合成（正弦泛音 + 平滑包络），不含噪声源，避免“沙沙”杂音和周期拼接的咔哒声。

def _fade(x, ms=6):
    k = min(int(ms / 1000 * SR), len(x) // 2)
    if k > 0:
        x[:k] *= np.linspace(0, 1, k)
        x[-k:] *= np.linspace(1, 0, k)
    return x


def pluck(freq, dur, bright=0.5):
    """拨弦（类似竖琴/小三弦）：高次泛音衰减更快。"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for h in range(1, 7):
        f = freq * h
        if f > 9000:
            break
        amp = (bright ** (h - 1)) / h
        dec = 0.9 / (1 + 0.8 * (h - 1)) * (220 / max(freq, 110)) ** 0.3
        out += amp * np.sin(2 * np.pi * f * t) * np.exp(-t / dec)
    att = np.clip(t / 0.004, 0, 1)
    return _fade(out * att * 0.6)


def flute(freq, dur, vib=5.0):
    """葫芦丝风格：纯谐波 + 渐入颤音（无气声噪声）。"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    depth = 0.005 * np.clip((t - 0.25) / 0.4, 0, 1)
    ph = 2 * np.pi * freq * t + (freq * depth / vib) * np.sin(2 * np.pi * vib * t)
    tone = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    drone = 0.12 * np.sin(np.pi * freq * t)
    return _fade((tone + drone) * env_adsr(n, 0.09, 0.2, 0.75, min(0.3, dur / 3)))


def pad(freqs, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in freqs:
        for det in (-0.08, 0.0, 0.08):
            ff = f * 2 ** (det / 12)
            out += np.sin(2 * np.pi * ff * t + rng.uniform(0, 6)) * 0.33
    return _fade(out / len(freqs) * env_adsr(n, dur * 0.35, 0.1, 0.9, dur * 0.4), 20)


def highpass(x, fc=80):
    """一阶高通，去掉低频轰鸣。"""
    a = 1 / (1 + 2 * np.pi * fc / SR)
    from scipy.signal import lfilter
    return lfilter([a, -a], [1, -a], x)


def soft_limit(x, ceiling=0.84):
    """tanh 软限幅，峰值约 -1.5 dB。"""
    y = x / ceiling
    np.tanh(y, out=y)
    y *= ceiling
    return y


# ---------------- 音效 ----------------
def sfx_bell(strength=1.0):
    """古老铜钟：非谐分音 + 长衰减 + 击打瞬态。"""
    dur = 3.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = 392
    partials = [(0.5, 1.0, 1.4), (1.0, 0.8, 1.1), (1.19, 0.5, 0.9), (1.56, 0.4, 0.7),
                (2.0, 0.35, 0.5), (2.51, 0.25, 0.4), (3.01, 0.15, 0.3)]
    out = np.zeros(n)
    for ratio, amp, dec in partials:
        beat = 1 + 0.004 * np.sin(2 * np.pi * 1.7 * t)
        out += amp * np.sin(2 * np.pi * f0 * ratio * t * beat) * np.exp(-t / dec)
    click = np.sin(2 * np.pi * 1800 * t) * np.exp(-t / 0.006) * 0.3
    return (out * 0.45 + click) * strength


def sfx_chirp(n_notes=3, base=3200):
    out = []
    for _ in range(n_notes):
        d = rng.uniform(0.06, 0.13)
        n = int(d * SR)
        t = np.arange(n) / SR
        f = base * rng.uniform(0.85, 1.25)
        sweep = f * (1 + rng.uniform(0.2, 0.5) * np.sin(np.pi * t / d))
        ph = 2 * np.pi * np.cumsum(sweep) / SR
        s = np.sin(ph) * np.sin(np.pi * t / d) ** 2
        out.append(s)
        out.append(np.zeros(int(rng.uniform(0.03, 0.09) * SR)))
    return np.concatenate(out) * 0.35


def sfx_birds(dur=2.0):
    n = int(dur * SR)
    out = np.zeros(n)
    tpos = 0.0
    while tpos < dur - 0.4:
        c = sfx_chirp(rng.integers(2, 5), rng.choice([2600, 3300, 4100]))
        i = int(tpos * SR)
        out[i:i + len(c)] += c[: n - i]
        tpos += rng.uniform(0.25, 0.6)
    return out


def sfx_sparkle(dur=1.2):
    n = int(dur * SR)
    out = np.zeros(n)
    notes = [88, 91, 93, 95, 98, 100]
    for k in range(9):
        i = int(k * 0.07 * SR)
        f = midi_hz(rng.choice(notes))
        m = int(0.6 * SR)
        t = np.arange(m) / SR
        s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.18)
        out[i:i + m] += s[: n - i] * 0.18
    return out


def sfx_whoosh(dur=0.9):
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    k = 60
    noise = np.convolve(noise, np.ones(k) / k, mode="same")
    return noise * np.sin(np.pi * t / dur) ** 2 * 0.6


def sfx_pop():
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    f = 500 + 900 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.05) * 0.35


def sfx_monkey():
    """俏皮的小猴“吱吱”声（短促上滑音）。"""
    out = []
    for _ in range(3):
        d = 0.09
        n = int(d * SR)
        t = np.arange(n) / SR
        f = 1400 + 1600 * t / d
        out.append(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.08 * np.sin(np.pi * t / d))
        out.append(np.zeros(int(0.05 * SR)))
    return np.concatenate(out)


def sfx_tiptoe():
    """小碎步。"""
    out = np.zeros(int(1.0 * SR))
    for k in range(8):
        i = int(k * 0.11 * SR)
        n = int(0.04 * SR)
        t = np.arange(n) / SR
        out[i:i + n] += np.sin(2 * np.pi * 220 * t) * np.exp(-t / 0.01) * 0.25
    return out


def sfx_boing():
    """卡通“啵嘤”下滑音（知识点视频用：写错了）。"""
    d = 0.55
    n = int(d * SR)
    t = np.arange(n) / SR
    f = 420 * np.exp(-t * 2.2) * (1 + 0.08 * np.sin(2 * np.pi * 11 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.01) * np.exp(-t / 0.22) * 0.4


def sfx_tick():
    """倒计时滴答。"""
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 1500 * t) * np.exp(-t / 0.015) * 0.35


def sfx_ding():
    """答对的清脆“叮”：两个纯音叠加。"""
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1318.5 * t) + 0.6 * np.sin(2 * np.pi * 1975.5 * t)) * np.exp(-t / 0.35) * np.minimum(1, t / 0.003) * 0.25


SFX = {"bell": sfx_bell, "birds": sfx_birds, "sparkle": sfx_sparkle, "whoosh": sfx_whoosh,
       "pop": sfx_pop, "monkey": sfx_monkey, "tiptoe": sfx_tiptoe, "chirp": sfx_chirp,
       "boing": sfx_boing, "tick": sfx_tick, "ding": sfx_ding}


# ---------------- 背景音乐 ----------------
def bgm_folk(total, bpm=76, key=62):
    """D 宫五声：I–vi–IV–V 循环，拨弦分解和弦 + 柔和铺底 + 葫芦丝旋律。"""
    n = int(total * SR)
    out = np.zeros(n + SR * 4)
    beat = 60 / bpm
    bar = beat * 4
    chords = [[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2]]  # D, Bm, G, A（相对 key）
    arp = [0, 1, 2, 1, 2, 1, 0, 2]
    # 旋律：五声音阶（相对 key：0 2 4 7 9 12 14）
    melody = [
        [(9, 1), (7, 0.5), (4, 0.5), (7, 2)],
        [(4, 1), (2, 0.5), (0, 0.5), (2, 2)],
        [(0, 0.5), (2, 0.5), (4, 1), (7, 1), (9, 1)],
        [(7, 1.5), (4, 0.5), (2, 2)],
        [(9, 1), (12, 0.5), (9, 0.5), (7, 2)],
        [(4, 1), (7, 0.5), (4, 0.5), (2, 2)],
        [(0, 0.5), (2, 0.5), (4, 0.5), (2, 0.5), (0, 1), (-3, 1)],
        [(0, 3), (None, 1)],
    ]
    nbars = int(total / bar) + 1
    for b in range(nbars):
        t0 = b * bar
        ch = chords[b % 4]
        # 铺底
        p = pad([midi_hz(key - 12 + c) for c in ch], bar * 1.05) * 0.10
        i = int(t0 * SR)
        out[i:i + len(p)] += p[: len(out) - i]
        # 低音
        bass = pluck(midi_hz(key - 24 + ch[0]), bar, 0.3) * 0.35
        out[i:i + len(bass)] += bass[: len(out) - i]
        # 分解和弦（八分音符）
        for k, a in enumerate(arp):
            tt = t0 + k * beat / 2
            note = key + ch[a] + (12 if k in (3, 5) else 0)
            s = pluck(midi_hz(note), beat * 1.5, 0.7) * 0.16
            j = int(tt * SR)
            out[j:j + len(s)] += s[: len(out) - j]
        # 旋律（从第 3 小节开始，隔一遍休息一遍，避免喧宾夺主）
        if b >= 2 and (b // 8) % 2 == 0:
            tt = t0
            for note, length in melody[b % 8]:
                if note is not None:
                    s = flute(midi_hz(key + 12 + note), length * beat * 0.98) * 0.07
                    j = int(tt * SR)
                    out[j:j + len(s)] += s[: len(out) - j]
                tt += length * beat
    out = out[:n]
    # 淡入淡出
    fade = int(2.0 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-int(3.5 * SR):] *= np.linspace(1, 0, int(3.5 * SR))
    return out


def _put(out, sig, t, gain):
    j = int(t * SR)
    if 0 <= j < len(out):
        out[j:j + len(sig)] += sig[: len(out) - j] * gain


def bgm_playful(total, bpm=100, key=60):
    """童话寓言：C 大调 I–IV–V–I，跳音拨弦 + 八分低音 + 高音铃片旋律，轻快活泼。"""
    out = np.zeros(int(total * SR) + SR * 4)
    beat = 60 / bpm
    bar = beat * 4
    chords = [[0, 4, 7], [5, 9, 12], [7, 11, 14], [0, 4, 7], [-3, 0, 4], [5, 9, 12], [2, 5, 9], [7, 11, 14]]
    melody = [
        [(7, .5), (9, .5), (7, .5), (4, .5), (7, 1), (None, 1)],
        [(9, .5), (12, .5), (9, .5), (5, .5), (9, 1), (None, 1)],
        [(11, .5), (9, .5), (7, .5), (5, .5), (4, .5), (2, .5), (None, 1)],
        [(4, .5), (7, .5), (12, 1), (None, 2)],
        [(9, .5), (7, .5), (4, .5), (7, .5), (9, 1), (None, 1)],
        [(12, .5), (9, .5), (5, .5), (9, .5), (12, 1), (None, 1)],
        [(14, .5), (12, .5), (9, .5), (5, .5), (2, 1), (None, 1)],
        [(7, .5), (11, .5), (14, .5), (11, .5), (7, 1), (None, 1)],
    ]
    for b in range(int(total / bar) + 1):
        t0 = b * bar
        ch = chords[b % 8]
        _put(out, pad([midi_hz(key - 12 + c) for c in ch], bar * 1.02), t0, 0.06)
        for k in range(4):  # 低音：根音-五音跳动
            nt = key - 24 + ch[0] + (7 if k % 2 else 0)
            _put(out, pluck(midi_hz(nt), beat * 0.6, 0.35), t0 + k * beat, 0.30)
        for k in range(8):  # 反拍跳音和弦
            if k % 2:
                for c in ch:
                    _put(out, pluck(midi_hz(key + c), beat * 0.35, 0.8), t0 + k * beat / 2, 0.07)
        if b >= 2 and (b // 8) % 2 == 0:
            tt = t0
            for note, ln in melody[b % 8]:
                if note is not None:
                    _put(out, pluck(midi_hz(key + 24 + note), ln * beat * 1.6, 0.95), tt, 0.09)
                tt += ln * beat
    return _fade_bgm(out[:int(total * SR)])


def bgm_poetic(total, bpm=58, key=57):
    """古诗文言：A 羽调五声（A C D E G），古筝式长余音拨弦 + 刮奏 + 五度持续音，疏朗留白。"""
    out = np.zeros(int(total * SR) + SR * 6)
    beat = 60 / bpm
    bar = beat * 4
    scale = [0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24]
    phrases = [
        [(7, 1), (10, 1), (12, 2)],
        [(15, 1.5), (12, .5), (10, 2)],
        [(7, 1), (5, 1), (3, 1), (5, 1)],
        [(0, 3), (None, 1)],
        [(12, 1), (15, 1), (17, 2)],
        [(19, 1), (17, .5), (15, .5), (12, 2)],
        [(10, 1), (7, 1), (5, 2)],
        [(7, 3), (None, 1)],
    ]
    roots = [0, -4, -2, 0, 3, -2, -4, 0]  # A, F, G, A, C, G, F, A（相对）
    for b in range(int(total / bar) + 1):
        t0 = b * bar
        r = roots[b % 8]
        _put(out, pad([midi_hz(key - 12 + r), midi_hz(key - 5 + r)], bar * 1.05), t0, 0.07)
        _put(out, pluck(midi_hz(key - 12 + r), bar * 1.5, 0.25), t0, 0.28)
        if b % 4 == 0:  # 刮奏：五声音阶快速上行
            for k, sc in enumerate(scale[:8]):
                _put(out, pluck(midi_hz(key + sc), 2.5, 0.6), t0 + k * 0.05, 0.05)
        if b >= 1 and (b // 8) % 2 == 0:
            tt = t0
            for note, ln in phrases[b % 8]:
                if note is not None:
                    s = pluck(midi_hz(key + 12 + note), max(ln * beat * 1.8, 1.8), 0.55)
                    _put(out, s, tt, 0.13)
                    if ln >= 1.5:  # 揉弦：长音后补一个轻的回音
                        _put(out, pluck(midi_hz(key + 12 + note), 1.5, 0.3), tt + ln * beat * 0.5, 0.04)
                tt += ln * beat
    return _fade_bgm(out[:int(total * SR)])


def bgm_solemn(total, bpm=56, key=50):
    """历史英雄：D 小调 i–VI–III–VII，低音铺底 + 慢速分解和弦 + 低音区长笛，庄重深沉。"""
    out = np.zeros(int(total * SR) + SR * 6)
    beat = 60 / bpm
    bar = beat * 4
    chords = [[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]]  # Dm, Bb, F, C
    melody = [
        [(7, 2), (5, 1), (3, 1)],
        [(3, 2), (2, 1), (0, 1)],
        [(3, 1), (5, 1), (7, 2)],
        [(5, 3), (None, 1)],
        [(10, 2), (8, 1), (7, 1)],
        [(7, 2), (5, 1), (3, 1)],
        [(2, 1), (3, 1), (5, 2)],
        [(2, 3), (None, 1)],
    ]
    for b in range(int(total / bar) + 1):
        t0 = b * bar
        ch = chords[b % 4]
        _put(out, pad([midi_hz(key + c) for c in ch] + [midi_hz(key - 12 + ch[0])], bar * 1.08), t0, 0.12)
        _put(out, pluck(midi_hz(key - 12 + ch[0]), bar * 1.2, 0.2), t0, 0.32)
        _put(out, pluck(midi_hz(key - 12 + ch[0]), bar * 0.8, 0.2), t0 + 2 * beat, 0.18)
        for k, a in enumerate([0, 1, 2, 1]):
            _put(out, pluck(midi_hz(key + 12 + ch[a]), beat * 2.2, 0.4), t0 + k * beat, 0.08)
        if b >= 4 and (b // 8) % 2 == 1:
            tt = t0
            for note, ln in melody[b % 8]:
                if note is not None:
                    _put(out, flute(midi_hz(key + 12 + note), ln * beat * 0.98, vib=4.0), tt, 0.06)
                tt += ln * beat
    return _fade_bgm(out[:int(total * SR)])


def _fade_bgm(out):
    fade = int(2.0 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-int(3.5 * SR):] *= np.linspace(1, 0, int(3.5 * SR))
    return out


BGM_STYLES = {"folk": bgm_folk, "playful": bgm_playful, "poetic": bgm_poetic, "solemn": bgm_solemn}


def make_bgm(total, style="folk"):
    """style：folk 自然风光 / playful 童话寓言 / poetic 古诗文言 / solemn 历史英雄"""
    return BGM_STYLES[style](total) * {"poetic": 1.6, "solemn": 1.6}.get(style, 1.0)


def simple_reverb(x, mix=0.18):
    out = x.copy()
    for d, g in ((0.031, 0.5), (0.047, 0.42), (0.071, 0.35), (0.113, 0.27), (0.167, 0.2)):
        k = int(d * SR)
        out[k:] += x[:-k] * (g * mix * 2)  # 原地累加，不再建整段临时数组（长课省内存）
    return out


def _box(x, w):
    """等价于 np.convolve(x, np.ones(w)/w, mode="same")，用前缀和 O(n) 计算，结果 float32。"""
    off = (w - 1) // 2
    cs = np.zeros(len(x) + w, np.float64)
    cs[w - off:w - off + len(x)] = x
    np.cumsum(cs, out=cs)
    out = cs[w:] - cs[:-w]
    del cs
    out /= w
    return out.astype(np.float32)


def mix(total, voices, sfx_events, bgm_volume=0.5, bgm_style="folk", amb=None, amb_volume=0.7):
    """voices: [(start, wav_path)]；sfx_events: [(time, name, gain, pan)]；
    amb: 环境音（AI 视频自带的现场声，(n,2) 数组，已去掉人声），配音时自动压低。
    整段数组一律 float32、用完即删：16 分钟的课 float64 写法峰值约 4.5GB，8GB 机器被 OOM（2026-11-29）。"""
    n = int(total * SR)
    voice = np.zeros(n, np.float32)
    for start, path in voices:
        v = read_wav(path)
        i = int(start * SR)
        voice[i:i + len(v)] += v[: n - i]
    # 配音时压低 BGM（平滑包络）
    duck_env = _box((np.abs(voice) > 0.01).astype(np.float32), int(0.25 * SR))
    duck_env *= 4
    np.clip(duck_env, 0, 1, out=duck_env)
    duck_env = _box(duck_env, int(0.4 * SR))
    bgm = make_bgm(total, bgm_style).astype(np.float32)
    bgm = simple_reverb(bgm)
    bgm *= (1 - 0.55 * duck_env)
    bgm *= bgm_volume
    L = bgm
    R = bgm.copy()
    # 立体声微展宽
    d = int(0.012 * SR)
    R[d:] = bgm[:-d]
    del bgm
    if amb is not None:
        m = min(n, len(amb))
        g = (1 - 0.6 * duck_env[:m]) * amb_volume
        L[:m] += amb[:m, 0] * g
        R[:m] += amb[:m, 1] * g
        del g
    del duck_env
    for t, name, gain, pan in sfx_events:
        s = SFX[name]() * gain
        s = simple_reverb(s, 0.25)
        i = int(t * SR)
        if i >= n:
            continue
        seg = s[: n - i]
        L[i:i + len(seg)] += seg * (1 - max(pan, 0))
        R[i:i + len(seg)] += seg * (1 + min(pan, 0))
    voice *= 1.25
    L += voice
    R += voice
    del voice
    L = highpass(L).astype(np.float32)
    R = highpass(R).astype(np.float32)
    stereo = np.stack([L, R], 1)
    del L, R
    peak = max(stereo.max(), -stereo.min())
    if peak > 0.95:
        stereo *= 0.95 / peak
    return soft_limit(stereo)
