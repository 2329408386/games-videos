"""二下 script.json 生成器：BASE + 每课 L[n] 覆盖。用法 python3 mkscript.py [课号...]
语速：二年级旁白 -8%，古诗 -10%（用户 2026-11-24 要求放慢）；各句/角色/台词 rate 随旁白同幅平移。"""
import json, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = json.load(open(f"{ROOT}/_units.json"))
V = lambda s: f"zh_{s}_uranus_bigtts"
M191, YB, VV, ZX, RY, SN = V("male_m191"), V("male_yuanboxiaoshu"), V("female_vv"), V("female_zhixingnv"), V("male_ruyaqingnian"), V("male_shaonianzixin")
TONG, MENG, MAMA, POPO = V("male_tiancaitongsheng"), V("female_mengyatou"), V("female_wenroumama"), V("female_popo")
def ss(d): return {str(k): (v if isinstance(v, dict) else {"context": v}) for k, v in d.items()}
def Q(seq, ctx=None):
    """quotes 简写：seq 是角色名列表，ctx {序号: 语气 或 {context, rate}}"""
    out = []
    for i, r in enumerate(seq):
        c = (ctx or {}).get(i)
        out.append({"role": r, **(c if isinstance(c, dict) else {"context": c})} if c and r else r)
    return out
POEM = dict(target=-10, recite={"style": "poem"}, bgm="poetic")
L = {}
L[1] = dict(voice=YB, context="给小朋友吟诵春天的古诗，明快、有韵律", **POEM,
            sent_style=ss({1: "赞美", 2: {"context": "惊奇、回味", "rate": "-3%"}, 4: "明丽", 5: {"context": "欢快、童趣", "rate": "-2%"}}),
            tts_replace={"草长莺飞": "草涨莺飞"})
L[2] = dict(voice=VV, bgm="folk", context="小朋友寻找春天，欢快、好奇、充满惊喜",
            sent_style=ss({0: "欢呼", 1: "欢呼", 3: "轻柔、俏皮", 5: "好奇、惊喜", 9: "欢呼", 12: {"context": "陶醉、欢快", "rate": "-3%"}}))
L[3] = dict(voice=VV, bgm="playful", context="给小朋友讲童话故事，温柔亲切、生动有趣",
            roles={"黄狗": {"voice": RY, "context": "热情的邮递员"}, "鼹鼠先生": {"voice": TONG, "context": "憨厚、老实"},
                   "刺猬太太": {"voice": MAMA, "context": "惊奇"}, "狐狸太太": {"voice": ZX, "context": "奇怪"},
                   "松鼠太太": {"voice": MENG, "context": "开心、温和"}},
            quotes=Q(["黄狗", "鼹鼠先生", "刺猬太太", "鼹鼠先生", "狐狸太太", "鼹鼠先生", "松鼠太太"],
                     {0: "大声喊", 2: "惊奇、赞叹", 3: "茫然", 4: "奇怪、赞叹", 5: "茫然", 6: "恍然大悟、开心"}),
            sent_style=ss({9: "懊丧", 11: {"context": "惊喜", "rate": "-3%"}, 19: "欢快"}))
L[4] = dict(voice=ZX, bgm="folk", context="讲述邓小平爷爷植树的故事，亲切、敬爱",
            roles={"邓爷爷": {"voice": YB, "context": "认真、慈祥的老爷爷"}},
            quotes=Q(["邓爷爷"], {0: "认真、连声"}),
            sent_style=ss({0: "郑重", 9: "欣慰", 10: {"context": "赞美、深情", "rate": "-3%"}}))
L[5] = dict(voice=VV, bgm="folk", target=-10, context="儿童诗朗诵，深情、温暖，寻找雷锋的足迹",
            sent_style=ss({1: "深情呼唤", 5: "深情呼唤", 9: {"context": "恍然、深情赞美", "rate": "-4%"}}))
L[6] = dict(voice=VV, bgm="playful", context="爸爸和孩子聊千人糕，亲切、生活化",
            roles={"爸爸": {"voice": M191, "context": "温和、耐心的爸爸"}, "孩子": {"voice": TONG, "context": "好奇的小男孩"}},
            quotes=Q(["爸爸", "孩子", "爸爸", "孩子", "爸爸", "孩子", "爸爸", "爸爸", "爸爸", "孩子"],
                     {1: "好奇", 3: "笑着", 7: "耐心讲解", 8: "意味深长", 9: "恍然大悟"}),
            sent_style=ss({5: "天真想象", 7: "疑惑"}))
L[7] = dict(voice=ZX, bgm="folk", context="讲述萨沙一家在森林里的故事，温柔、亲切",
            roles={"萨沙": {"voice": TONG, "context": "五岁的小男孩"}, "妈妈": {"voice": MAMA, "context": "温柔的妈妈"}},
            quotes=Q(["萨沙", "萨沙", "妈妈", "萨沙", "妈妈", "萨沙", "妈妈"],
                     {0: "惊喜地叫", 1: "不解", 3: "有点委屈", 5: "认真、期待", 6: "欣慰、赞扬"}),
            sent_style=ss({1: "赞美", 9: "紧张", 17: "怜惜"}))
L[8] = dict(voice=M191, bgm="poetic", target=-10, context="识字韵文，自豪、有节奏、铿锵",
            sent_style=ss({0: "自豪", 3: {"context": "激昂", "rate": "-3%"}}))
L[9] = dict(voice=VV, bgm="folk", target=-10, context="传统节日歌谣，欢快、有节奏、喜庆",
            sent_style=ss({0: "喜庆", 2: "轻缓", 6: "亲切", 7: {"context": "热闹、喜庆", "rate": "-2%"}}),
            tts_replace={"乞巧": "起巧"})
L[10] = dict(voice=RY, bgm="poetic", context="给小朋友讲“贝”字的来历，清晰、亲切、带点神秘",
             quotes=[None, None, None],
             sent_style=ss({1: "揭示", 4: "清晰"}))
L[11] = dict(voice=VV, bgm="playful", target=-10, context="报菜名，欢快、诱人、有节奏，每个菜名之间稍停",
             sent_style=ss({3: "开心"}))
L[12] = dict(voice=MENG, bgm="playful", target=-10, context="儿童诗，天真、充满想象、欢快",
             sent_style=ss({0: "得意、神秘", 4: {"context": "拖长音、惊叹", "rate": "-6%"}, 6: "惊喜", 8: {"context": "梦幻、轻柔", "rate": "-3%"}}),
             tts_replace={"结一个": "接一个"})
L[13] = dict(voice=ZX, bgm="folk", context="回忆一家人春天散步，温馨、轻快",
             roles={"妹妹": {"voice": MENG, "context": "撒娇的小妹妹"}, "妈妈": {"voice": MAMA, "context": "温和的妈妈"},
                    "爸爸": {"voice": M191, "context": "风趣的爸爸"}},
             quotes=Q(["妹妹", "妈妈", "爸爸", None, "妹妹"], {0: "撒娇", 2: "神秘、风趣", 4: "得意、开心"}),
             sent_style=ss({3: "开心", 5: "赞美"}))
L[14] = dict(voice=TONG, bgm="folk", context="小男孩讲喜鹊的故事，天真、充满童趣和想象",
             roles={"喜鹊阿姨": {"voice": MAMA, "context": "像妈妈教孩子"}, "喜鹊弟弟": {"voice": MENG, "context": "一群小鸟，稚嫩"},
                    "我": {"voice": TONG, "context": "天真的小男孩"}},
             quotes=Q(["喜鹊阿姨", "喜鹊弟弟", "喜鹊阿姨", "我", "喜鹊弟弟", "我"], {2: "提问", 3: "翻译、好奇", 4: "欢快", 5: "开心"}),
             sent_style=ss({3: "喜爱", 6: "喜爱", 20: {"context": "开心", "rate": "-2%"}}),
             tts_replace={"撑着": "称着"})
L[15] = dict(voice=YB, bgm="playful", context="给小朋友讲寓言故事，生动、风趣",
             roles={"街坊": {"voice": M191, "context": "好心劝告"}, "养羊人": {"voice": RY, "context": "满不在乎"},
                    "农夫": {"voice": RY, "context": "焦急的农夫"}},
             quotes=Q(["街坊", "养羊人", "农夫", "农夫"], {0: "着急劝告", 1: "满不在乎", 2: "焦急、自言自语", 3: "喘气、得意"}),
             sent_style=ss({0: "报题", 8: "后悔", 11: "报题", 18: {"context": "惋惜", "rate": "-3%"}}),
             tts_replace={"羊圈": "羊眷", "长高": "涨高", "长得快": "涨得快", "它们长": "它们涨"})
L[16] = dict(voice=SN, bgm="playful", context="第一人称回忆画杨桃，真诚、生动，老师的话要和蔼",
             roles={"同学甲": {"voice": TONG, "context": "嘲笑"}, "同学乙": {"voice": MENG, "context": "嘲笑"},
                    "同学们": {"voice": TONG, "context": "一群孩子齐声"}, "老师": {"voice": M191, "context": "严肃而和蔼的男老师"},
                    "同学": {"voice": MENG, "context": "坐到座位上的同学，有点不好意思"}},
             quotes=Q(["同学甲", "同学乙", "老师", "同学们", "老师", "同学们", "老师", "同学们", "老师", "同学", "老师", "同学", "老师", "老师"],
                      {6: "严肃", 7: "拖长音", 9: "犹豫", 11: "结巴、不好意思", 13: {"context": "和颜悦色、语重心长", "rate": "-3%"}}),
             sent_style=ss({12: "转折、严肃", 23: {"context": "深情", "rate": "-3%"}}))
L[17] = dict(voice=VV, bgm="playful", context="给小朋友讲童话故事，生动有趣，角色鲜明",
             roles={"老马": {"voice": MAMA, "context": "慈爱的马妈妈"}, "小马": {"voice": TONG, "context": "活泼的小马"},
                    "老牛": {"voice": M191, "context": "慢悠悠的老牛伯伯"}, "松鼠": {"voice": MENG, "context": "着急的小松鼠"}},
             quotes=Q(["老马", "小马", "老马", "小马", "老牛", "松鼠", "小马", "松鼠", "小马", "老马", "小马", "老马", "小马", "老马", "小马", "老马", "松鼠", "小马"],
                      {1: "连蹦带跳", 5: "大叫、着急", 7: "认真", 8: "叹气", 10: "难为情", 14: "低头、小声", 15: {"context": "亲切、耐心", "rate": "-3%"},
                       16: "大叫", 17: "坚定"}),
             sent_style=ss({28: {"context": "恍然大悟", "rate": "-3%"}}),
             tts_replace={"磨坊": "末坊", "刚没": "刚末"})
L[18] = dict(voice=YB, context="吟诵写景古诗，明丽、开阔", **POEM,
             sent_style=ss({1: "明丽", 2: "开阔", 4: "赞叹", 5: {"context": "赞美、余韵", "rate": "-3%"}}),
             tts_replace={"一行白鹭": "一航白鹭"})
L[19] = dict(voice=ZX, bgm="folk", context="描写雷雨前后的变化，先压抑紧张，后清新明朗",
             sent_style=ss({0: "低沉", 2: "紧张", 4: "紧张", 5: "急促的雨声", 8: "舒缓", 13: "惊喜", 16: {"context": "轻快", "rate": "-2%"}}))
L[20] = dict(voice=RY, bgm="folk", target=-10, context="科普儿童诗，亲切、清楚，像大哥哥教你认方向",
             sent_style=ss({0: "叮嘱", 11: {"context": "叮嘱、亲切", "rate": "-3%"}}),
             tts_replace={"枝叶稠": "枝叶愁"})
L[21] = dict(voice=RY, bgm="playful", context="科普讲解太空生活，好奇、有趣",
             sent_style=ss({1: "有趣", 10: "惊奇", 15: "有趣", 17: {"context": "提问、邀请", "rate": "-2%"}}),
             tts_replace={"处于": "楚于"})
L[22] = dict(voice=VV, bgm="playful", context="给小朋友讲童话，风趣、亲切",
             roles={"小兔子": {"voice": MENG, "context": "好奇的小兔"}, "大象": {"voice": M191, "context": "憨厚、慢悠悠"},
                    "小羊": {"voice": TONG, "context": "好奇"}},
             quotes=Q(["小兔子", "大象", "小兔子", "小羊", "大象", "大象"], {4: "不安、自言自语", 5: {"context": "想通了、坦然", "rate": "-3%"}}),
             sent_style=ss({9: "疑问", 11: "烦恼"}),
             tts_replace={"一扇，": "一山，"})
L[23] = dict(voice=VV, bgm="playful", context="童话故事，风趣、轻快，带着惊喜和好笑",
             quotes=[None, None, None],
             sent_style=ss({0: "无聊", 6: "好笑", 11: "辛苦", 15: {"context": "惊讶、好笑", "rate": "-2%"}}))
L[24] = dict(voice=VV, bgm="playful", context="童话故事，轻快、风趣",
             roles={"青蛙": {"voice": TONG, "context": "爱吆喝的青蛙"}, "老牛": {"voice": M191, "context": "慢悠悠"},
                    "野鸭": {"voice": MENG, "context": "挑剔"}},
             quotes=Q([None, "青蛙", "老牛", "青蛙", "野鸭", "青蛙", "青蛙", "青蛙"], {1: "大声吆喝", 7: "得意、夸耀"}),
             sent_style=ss({28: "愣住、恍然", 29: {"context": "满足", "rate": "-3%"}}),
             tts_replace={"长出了": "涨出了", "倒挺": "到挺"})
L[25] = dict(voice=ZX, bgm="folk", context="讲述小毛虫成长变化，温柔、充满希望",
             roles={"小毛虫": {"voice": MENG, "context": "稚嫩、好奇"}, "声音": {"voice": YB, "context": "温和而神秘"}},
             quotes=Q(["小毛虫", "声音", "声音"], {0: "好奇、轻声"}),
             sent_style=ss({2: "怜惜", 6: "坚定", 15: "惊喜", 17: {"context": "轻盈、悠远", "rate": "-3%"}}))
L[26] = dict(voice=M191, bgm="solemn", context="讲述神话故事，雄浑、有气势",
             sent_style=ss({0: "悠远", 5: "紧张", 7: "沉重", 8: "坚定", 10: "有力", 16: "低沉", 20: {"context": "欢快、赞美", "rate": "-3%"}}))
L[27] = dict(voice=M191, bgm="solemn", context="讲述黄帝的传说，庄重、亲切",
             roles={"黄帝": {"voice": YB, "context": "智慧、高兴"}},
             quotes=Q([None, "黄帝"], {1: "高兴、兴奋"}),
             sent_style=ss({3: "报小标题", 10: "报小标题", 20: {"context": "赞颂", "rate": "-3%"}}),
             tts_replace={"待在": "呆在", "待不住": "呆不住", "号召": "浩召"})
L[28] = dict(voice=M191, bgm="solemn", context="讲述大禹治水的故事，庄重、敬佩",
             sent_style=ss({1: "沉痛", 8: "敬佩", 12: {"context": "欣慰、赞颂", "rate": "-3%"}}),
             tts_replace={"鲧": "滚"})

TARGET = -8  # 二年级旁白（用户定：放慢，低年级 -6~-8%）
def _pct(r): return int(str(r).rstrip("%"))
def shift_rates(cfg, target):
    """sent_style/角色/台词里写的是相对旁白的偏移量（+0% 基准），这里换成绝对值"""
    f = lambda r: "%+d%%" % max(-25, min(0, _pct(r) + target))
    cfg["rate"] = "%+d%%" % target
    for v in (cfg.get("sent_style") or {}).values():
        if "rate" in v: v["rate"] = f(v["rate"])
    for v in (cfg.get("roles") or {}).values():
        if "rate" in v: v["rate"] = f(v["rate"])
    for v in cfg.get("quotes") or []:
        if isinstance(v, dict) and "rate" in v: v["rate"] = f(v["rate"])

def count_quotes(d):
    """外层引号数（跨段续引的段首“不算，与 build._speakers 一致）"""
    import re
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
    cfg = {"subject": "语文", "edition": "统编版", "volume": "二年级下册", "lesson_no": n, "unit": U[str(n)],
           "voice": VV, "rate": "+0%", "pitch": "+0Hz", "read_title": True, "read_author": False, "subtitle_max_chars": 12,
           "timing": {"intro": 2.0, "after_title": 2.0, "gap_sentence": 1.0, "gap_paragraph": 1.6, "outro": 6.5, "extra_pause_before": {}},
           "shots_note": "写实 AI 版镜头写在 shots.json。", "bgm": "folk", "sfx": []}
    cfg.update(L[n])
    shift_rates(cfg, cfg.pop("target", TARGET))
    if "quotes" in cfg:
        q = count_quotes(d)
        assert q == len(cfg["quotes"]), (n, q, len(cfg["quotes"]))
    json.dump(cfg, open(d + "script.json", "w"), ensure_ascii=False, indent=2)
    print("ok", n, os.path.basename(d[:-1]), cfg["rate"])
for n in (map(int, sys.argv[1:]) if sys.argv[1:] else sorted(L)): make(n)
