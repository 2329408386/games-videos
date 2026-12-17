"""六下 script.json 生成器：BASE + 每课 L[n] 覆盖。rate 写相对旁白 +0% 的偏移，shift_rates 统一下移到 TARGET。
用法 python3 mkscript.py [课号...]"""
import json, glob, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
U = json.load(open(f"{ROOT}/_units.json"))
V = lambda s: f"zh_{s}_uranus_bigtts"
M191, YB, VV, ZX, RY, SN = V("male_m191"), V("male_yuanboxiaoshu"), V("female_vv"), V("female_zhixingnv"), V("male_ruyaqingnian"), V("male_shaonianzixin")
TONG = V("male_tiancaitongsheng")
def ss(d): return {str(k): (v if isinstance(v, dict) else {"context": v}) for k, v in d.items()}
L = {}
exec(open(os.path.join(HERE, 'lessons_cfg.py')).read())
TARGET = -12  # 整册旁白 -12%（用户 2026-11-24 要求放慢）
def _pct(r): return int(str(r).rstrip("%"))
def shift_rates(cfg, target):
    f = lambda r: "%+d%%" % max(-25, min(0, _pct(r) + target))
    cfg["rate"] = "%+d%%" % target
    for v in (cfg.get("sent_style") or {}).values():
        if "rate" in v: v["rate"] = f(v["rate"])
    for v in (cfg.get("roles") or {}).values():
        if "rate" in v: v["rate"] = f(v["rate"])
    for v in cfg.get("quotes") or []:
        if isinstance(v, dict) and "rate" in v: v["rate"] = f(v["rate"])
def count_quotes(d):
    body = open(d + "text.txt").read().split("\n", 2)[2]
    n = depth = 0
    for p in [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]:
        for i, c in enumerate(p):
            if c == "“":
                if i == 0 and depth > 0: continue
                if depth == 0: n += 1
                depth += 1
            elif c == "”" and depth > 0: depth -= 1
    return n
def make(n):
    d = glob.glob(f"{ROOT}/{n:02d}-*/")[0]
    cfg = {"subject": "语文", "edition": "统编版", "volume": "六年级下册", "lesson_no": n, "unit": U[str(n)],
           "voice": VV, "rate": "+0%", "pitch": "+0Hz", "read_title": True, "read_author": False, "subtitle_max_chars": 12,
           "timing": {"intro": 2.0, "after_title": 2.0, "gap_sentence": 1.0, "gap_paragraph": 1.6, "outro": 6.5, "extra_pause_before": {}},
           "shots_note": "写实 AI 版镜头写在 shots.json。", "bgm": "folk", "sfx": []}
    cfg.update(L[n])
    if "extra_pause" in cfg: cfg["timing"]["extra_pause_before"] = {str(k): v for k, v in cfg.pop("extra_pause").items()}
    shift_rates(cfg, TARGET)
    q = count_quotes(d)
    if "quotes" in cfg: assert q == len(cfg["quotes"]), (n, q, len(cfg["quotes"]))
    body = open(d + "text.txt").read()
    for k, v in (cfg.get("tts_replace") or {}).items(): assert k in body and len(k) == len(v), (n, k)
    json.dump(cfg, open(d + "script.json", "w"), ensure_ascii=False, indent=2)
    print("ok", n, os.path.basename(d[:-1]), cfg["rate"], "quotes", q)
for n in (map(int, sys.argv[1:]) if sys.argv[1:] else sorted(L)): make(n)
