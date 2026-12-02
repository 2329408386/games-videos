"""五下 script.json 生成器：BASE + 每课 L[n] 覆盖。rate 写相对旁白 +0% 的偏移，shift_rates 统一下移到 TARGET。
用法 python3 mkscript.py [课号...]"""
import json, glob, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
U = json.load(open(f"{ROOT}/_units.json"))
V = lambda s: f"zh_{s}_uranus_bigtts"
M191, YB, VV, ZX, RY, SN = V("male_m191"), V("male_yuanboxiaoshu"), V("female_vv"), V("female_zhixingnv"), V("male_ruyaqingnian"), V("male_shaonianzixin")
TONG = V("male_tiancaitongsheng")
def ss(d): return {str(k): (v if isinstance(v, dict) else {"context": v}) for k, v in d.items()}
L = {}
L[19] = dict(voice=ZX, bgm="folk", context="描绘荷兰牧场，舒缓、恬静、充满赞美，像一首田园诗",
             sent_style=ss({0: {"context": "开阔、赞美", "rate": "-4%"}, 7: "赞叹、肯定", 14: "赞叹、肯定",
                            21: {"context": "宁静、渐渐安静下来", "rate": "-6%"}, 23: {"context": "轻柔、悠远", "rate": "-8%"},
                            24: {"context": "深情、回味", "rate": "-8%"}}),
             tts_replace={"圈里": "眷里"})
L[20] = dict(voice=ZX, bgm="folk", context="面对金字塔，赞叹、开阔、充满向往；后半部分资料清晰、平稳地介绍",
             sent_style=ss({0: "报小标题，平稳", 1: {"context": "悠远、赞叹", "rate": "-6%"}, 4: {"context": "惊叹、开阔", "rate": "-4%"},
                            10: "崇敬、自豪", 12: {"context": "悠远、遐想", "rate": "-8%"}, 13: "报小标题，平稳",
                            26: "惊奇", 27: "报小标题，平稳"}),
             tts_replace={"黄澄澄": "黄瞪瞪"})
L[21] = dict(voice=M191, bgm="poetic", context="诵读古文，从容、有韵味，带着对聪慧孩子的欣赏", recite={"style": "prose"},
             roles={"孔君平": {"voice": YB, "context": "长辈，笑着打趣"}, "儿": {"voice": TONG, "context": "九岁男孩，机灵、有礼貌"}},
             quotes=[{"role": "孔君平", "context": "指着杨梅打趣", "rate": "-4%"}, {"role": "儿", "context": "不慌不忙、巧妙应答", "rate": "-4%"}],
             sent_style=ss({0: {"context": "赞赏", "rate": "-6%"}}),
             tts_replace={"为设果": "位设果", "应声": "映声"})
L[22] = dict(voice=YB, bgm="playful", context="娓娓道来，幽默风趣，像长辈拿五根手指打趣",
             sent_style=ss({4: "转折、赞许", 11: "打抱不平的幽默", 13: "幽默", 21: "风趣", 24: "略带调侃",
                            26: "调侃", 31: "设问、轻快", 35: {"context": "意味深长、语重心长", "rate": "-8%"}}),
             tts_replace={"揿电铃": "沁电铃", "轧伤": "亚伤", "养尊处优": "养尊楚优"})
L[23] = dict(voice=SN, bgm="playful", context="少年回忆童年趣事，天真、得意又带点自嘲的幽默",
             roles={"老师": {"voice": RY, "context": "乡村男老师，耐心、和蔼"},
                    "我们": {"voice": TONG, "context": "九岁的孩子，好奇"},
                    "我": {"voice": TONG, "context": "九岁男孩，自言自语"},
                    "女教师": {"voice": ZX, "context": "年轻女教师，严厉"},
                    "少年": {"voice": TONG, "context": "十二岁男孩，结结巴巴"}},
             quotes=[{"role": "老师", "context": "和蔼地解释"}, {"role": "我们", "context": "好奇地追问"}, "老师",
                     {"role": "我们", "context": "追问"}, {"role": "老师", "context": "神秘"},
                     {"role": "我们", "context": "万分惊讶"}, {"role": "老师", "context": "笑着讲解"},
                     {"role": "我", "context": "自言自语、苦思"}, {"role": "我", "context": "恍然大悟、兴奋"},
                     {"role": "女教师", "context": "生气、严厉"}, {"role": "少年", "context": "结结巴巴、窘迫"},
                     {"role": "女教师", "context": "气极、大声"}, None],
             sent_style=ss({2: "调侃", 5: {"context": "陶醉、轻盈", "rate": "-4%"}, 7: {"context": "陶醉", "rate": "-4%"},
                            25: {"context": "苦思后忽然开窍", "rate": "-6%"}, 27: "格外高兴、得意",
                            41: "窘迫", 44: {"context": "自嘲、豁达", "rate": "-6%"}}),
             tts_replace={"长身体": "涨身体", "才长？": "才涨？"})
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
    cfg = {"subject": "语文", "edition": "统编版", "volume": "五年级下册", "lesson_no": n, "unit": U[str(n)],
           "voice": VV, "rate": "+0%", "pitch": "+0Hz", "read_title": True, "read_author": False, "subtitle_max_chars": 12,
           "timing": {"intro": 2.0, "after_title": 2.0, "gap_sentence": 1.0, "gap_paragraph": 1.6, "outro": 6.5, "extra_pause_before": {}},
           "shots_note": "写实 AI 版镜头写在 shots.json。", "bgm": "folk", "sfx": []}
    cfg.update(L[n])
    shift_rates(cfg, TARGET)
    q = count_quotes(d)
    if "quotes" in cfg: assert q == len(cfg["quotes"]), (n, q, len(cfg["quotes"]))
    body = open(d + "text.txt").read()
    for k, v in (cfg.get("tts_replace") or {}).items(): assert k in body and len(k) == len(v), (n, k)
    json.dump(cfg, open(d + "script.json", "w"), ensure_ascii=False, indent=2)
    print("ok", n, os.path.basename(d[:-1]), cfg["rate"], "quotes", q)
for n in (map(int, sys.argv[1:]) if sys.argv[1:] else sorted(L)): make(n)
