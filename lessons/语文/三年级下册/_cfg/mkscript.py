"""三下 script.json 生成器：BASE + 每课 L[n] 覆盖。用法 python3 mkscript.py [课号...]
语速：三年级旁白统一 -8%，古诗/文言 -12%（用户 2026-11-24 要求放慢）；各句/角色/台词 rate 随旁白同幅平移。"""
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
POEM = dict(target=-12, recite={"style": "poem"}, bgm="poetic")
L = {}
L[1] = dict(voice=YB, context="吟诵春天的古诗，清新、明快、有韵律", **POEM,
            sent_style=ss({1: "明丽、舒展", 2: "恬静、温暖", 4: "清新、欣喜", 5: "生机勃勃", 7: "轻快", 8: {"context": "悠然、余韵", "rate": "-4%"}}),
            tts_replace={"曾几": "增挤"})
L[2] = dict(voice=VV, bgm="folk", context="轻快、明丽地描绘春天的小燕子，充满喜爱",
            sent_style=ss({0: "喜爱、亲切", 1: {"context": "烂漫、陶醉", "rate": "-4%"}, 3: "轻快、灵动", 4: "轻柔",
                           6: {"context": "由衷赞叹", "rate": "-4%"}}))
L[3] = dict(voice=VV, bgm="folk", context="小姑娘看荷花，清新、陶醉、带着想象的喜悦",
            sent_style=ss({0: "欣喜", 9: "赞叹", 10: "赞叹", 11: "惊叹", 12: {"context": "轻柔、梦幻", "rate": "-4%"},
                           17: {"context": "梦幻、轻柔", "rate": "-4%"}, 18: "恍然、俏皮"}),
            tts_replace={"挨挨挤挤": "哎哎挤挤"})
L[4] = dict(voice=YB, bgm="playful", context="老作家讲昆虫，风趣、亲切、絮絮道来，带着童心",
            sent_style=ss({10: "好奇、遐想", 11: {"context": "连连摇头、好笑"}, 12: "好笑", 16: "赞许", 23: "幽默、劝说",
                           25: "模仿声音、俏皮", 31: "风趣", 45: "嫌弃、好笑"}),
            tts_replace={"琢磨": "昨磨", "严丝合缝": "严丝合凤", "一泡褐色": "一抛褐色", "长了一对": "涨了一对"})
L[5] = dict(voice=M191, bgm="poetic", target=-12, context="诵读文言寓言，古朴、节奏分明，结尾意味深长", recite={"style": "prose"},
            sent_style=ss({2: "惊奇", 3: "痴心妄想", 4: {"context": "意味深长", "rate": "-4%"}}),
            tts_replace={"兔走": "兔奏"})
L[6] = dict(voice=VV, bgm="playful", context="讲寓言故事，生动有趣",
            roles={"狼": {"voice": RY, "context": "狡猾，装得可怜巴巴"}, "老山羊": {"voice": M191, "context": "沉稳、睿智的老山羊"}},
            quotes=Q(["狼", "老山羊", "狼", "老山羊", "狼", "老山羊", "老山羊", "狼", "老山羊", "狼", "老山羊"],
                     {0: "讨好、套近乎", 2: "装可怜、假惺惺", 3: "怀疑", 4: "眯着眼、花言巧语", 6: "看穿、不屑", 7: "着急",
                      8: "严肃、看透一切", 9: "凶相毕露、恶狠狠", 10: "轻蔑、平静"}),
            sent_style=ss({9: "滑稽", 13: "干脆"}),
            tts_replace={"的的确确": "嫡嫡确确"})
L[7] = dict(voice=VV, bgm="playful", context="讲寓言故事，生动有起伏，追逐时紧张",
            roles={"鹿": {"voice": SN, "context": "爱美、有点自负的鹿"}},
            quotes=Q(["鹿"] * 4, {0: "惊奇", 1: "得意、陶醉", 2: "嫌弃、叹气", 3: {"context": "感慨、领悟", "rate": "-4%"}}),
            sent_style=ss({12: "紧张、惊恐", 13: "紧张", 14: "紧张有力", 15: "揪心", 17: "拼尽全力", 18: "松一口气"}),
            tts_replace={"匀称": "匀趁"})
L[8] = dict(voice=M191, bgm="folk", context="朗诵寓言诗，娓娓道来、富有哲理",
            roles={"池子": {"voice": ZX, "context": "慵懒、自鸣得意的池子"}, "河流": {"voice": MAMA, "context": "开阔、坚定、自豪的河流"}},
            quotes=Q(["池子", "池子", "河流", "河流"], {0: "懒洋洋、好奇", 1: "慵懒、得意", 2: "惊讶", 3: "坚定、自豪"}),
            sent_style=ss({9: "郑重", 10: "惋惜", 11: {"context": "郑重、发人深省", "rate": "-4%"}, 12: {"context": "郑重、发人深省", "rate": "-6%"}}))
L[9] = dict(voice=RY, bgm="folk", context="科普讲解海底世界，亲切、好奇、带着惊叹",
            sent_style=ss({0: "设问、神秘", 4: "惊奇、神秘", 5: "设问", 8: "有趣", 12: "惊叹", 20: {"context": "赞叹", "rate": "-4%"}}))
L[10] = dict(voice=YB, bgm="folk", context="科学家讲自己的实验，认真、细致、充满好奇",
             roles={"小女儿": {"voice": MENG, "context": "激动的小姑娘"}},
             quotes=Q(["小女儿"], {0: "激动、高声喊"}),
             sent_style=ss({7: "疑惑", 8: "担心", 14: "惊喜", 16: {"context": "感叹、敬畏", "rate": "-4%"}}))
L[11] = dict(voice=SN, bgm="playful", context="少年讲养小虾的乐趣，活泼、好奇、喜爱",
             sent_style=ss({3: "灵机一动", 7: "有趣", 9: "绘声绘色", 11: "惊奇", 16: "惊喜"}),
             tts_replace={"长着青苔": "涨着青苔"})
L[12] = dict(voice=YB, context="吟诵节日古诗，有韵律、有意境", **POEM,
             sent_style=ss({1: "喜庆、热闹", 2: "明亮、欢欣", 4: {"context": "凄迷、哀伤", "rate": "-4%"}, 5: "询问",
                            6: "悠远", 8: {"context": "孤独、思念", "rate": "-4%"}, 9: {"context": "深情思念", "rate": "-6%"}}))
L[13] = dict(voice=RY, bgm="poetic", context="讲述造纸术的历史，清晰、自豪",
             sent_style=ss({0: {"context": "郑重、自豪", "rate": "-4%"}, 6: "风趣", 10: "郑重", 14: {"context": "自豪", "rate": "-4%"}}),
             tts_replace={"盛放": "承放", "朝鲜": "潮鲜"})
L[14] = dict(voice=RY, bgm="poetic", context="介绍赵州桥，清晰、自豪、赞叹",
             sent_style=ss({2: "赞叹", 7: "自豪", 8: "赞美", 12: "惊叹", 13: {"context": "自豪、郑重", "rate": "-4%"}}),
             tts_replace={"洨河": "淆河"})
L[15] = dict(voice=RY, bgm="poetic", context="介绍名画，生动、亲切、带着赞叹",
             sent_style=ss({6: "热闹、兴致勃勃", 11: "有趣", 12: "紧张", 13: "紧张、松一口气", 16: "赞叹", 17: {"context": "感慨", "rate": "-4%"}}),
             tts_replace={"一乘轿子": "一剩轿子", "那乘轿子": "那剩轿子"})
L[16] = dict(voice=VV, bgm="playful", context="讲有趣的童话，轻快、俏皮、充满想象",
             roles={"小男孩": {"voice": TONG, "context": "放风筝的小男孩"}, "鸟太太": {"voice": MAMA, "context": "忙碌的鸟妈妈"},
                    "白菜小姐": {"voice": MENG, "context": "机灵的女孩"}, "胡萝卜先生": {"voice": YB, "context": "憨厚的先生"}},
             quotes=Q(["小男孩", "鸟太太", "白菜小姐", "胡萝卜先生"], {0: "惊喜、自言自语", 1: "高兴、松了口气", 2: "热心", 3: "得意、开心"}),
             sent_style=ss({4: "俏皮", 6: "风趣", 24: "肯定、开心"}),
             tts_replace={"长着浓密": "涨着浓密", "胡子长在": "胡子涨在", "已经长了多长": "已经涨了多长", "一直长": "一直涨",
                          "发疯地长": "发疯地涨", "系在": "记在", "系一根": "记一根", "系住了": "记住了"})
L[17] = dict(voice=VV, bgm="playful", context="小女孩英英讲自己的奇妙幻想，天真、俏皮",
             roles={"妈妈": {"voice": MAMA, "context": "温柔、带着笑意"}, "小狐狸": {"voice": SN, "context": "小狐狸"},
                    "小鳄鱼": {"voice": TONG, "context": "小鳄鱼"}, "小松鼠": {"voice": MENG, "context": "小松鼠"},
                    "小白兔": {"voice": MENG, "context": "小白兔，认真"}},
             quotes=Q(["妈妈", "妈妈", "妈妈", "妈妈", None, None, "小狐狸", "小鳄鱼", "小松鼠", "小鳄鱼", "小白兔", "妈妈"],
                      {0: "远远地喊", 1: "提高嗓门喊", 2: "客气", 3: "客气、礼貌", 6: "疑惑", 7: "疑问", 8: "不服气",
                       9: "猜测", 10: "认真、发现", 11: "笑着、了然"}),
             sent_style=ss({6: "惊喜", 8: "俏皮、得意", 17: "又高兴又失望", 29: "馋", 38: "苦恼", 42: "温暖", 43: "惊讶、俏皮"}),
             tts_replace={"会长什么": "会涨什么", "长满": "涨满"})
L[18] = dict(voice=VV, bgm="folk", context="朗诵儿童诗，清新、活泼，画面感强",
             sent_style=ss({1: "轻柔", 3: "惊喜、欢快", 6: "欢快", 7: "俏皮", 9: "清爽", 11: "欢快、俏皮"}))
L[19] = dict(voice=ZX, bgm="poetic", context="回忆童年吹肥皂泡，温柔、细腻、充满诗意",
             sent_style=ss({5: "赞美", 8: {"context": "屏息、紧张", "rate": "-4%"}, 9: {"context": "梦幻、珍爱", "rate": "-4%"},
                            11: "轻柔、神往", 13: {"context": "快乐、骄傲、充满希望", "rate": "-4%"}}),
             tts_replace={"和弄和弄": "货弄货弄", "扇送": "山送", "扇得": "山得", "屏住": "丙住"})
L[20] = dict(voice=ZX, bgm="folk", context="温和地讲述列宁和小男孩的故事，亲切、含蓄",
             roles={"列宁": {"voice": YB, "context": "慈祥、温和"}, "男孩": {"voice": TONG, "context": "小男孩"}},
             quotes=Q(["列宁", "男孩", "列宁", "列宁", "男孩", "列宁", "男孩", "列宁"],
                      {0: "关切", 1: "吞吞吐吐、心虚", 2: "惋惜", 3: "自言自语、惋惜", 4: "鼓起勇气", 5: "惊讶、有意地问",
                       6: "肯定", 7: "微笑、温和"}),
             sent_style=ss({5: "担忧", 17: "惭愧", 20: {"context": "温暖、含蓄", "rate": "-4%"}}))
L[21] = dict(voice=ZX, bgm="folk", context="讲述宋庆龄小时候守信的故事，亲切、温暖",
             roles={"庆龄": {"voice": MENG, "context": "懂事、坚定的小女孩"}, "爸爸": {"voice": M191, "context": "慈爱"},
                    "妈妈": {"voice": MAMA, "context": "温柔"}},
             quotes=Q(["爸爸", "庆龄", "爸爸", "庆龄", "妈妈", "庆龄", "妈妈", "妈妈", "妈妈", "庆龄"],
                      {0: "奇怪", 1: "着急", 2: "劝说", 3: "着急、坚持", 4: "商量", 5: "坚定、认真", 6: "欣慰", 7: "笑着",
                       8: "心疼", 9: "坦然、坚定"}),
             sent_style=ss({2: "喜爱", 19: "心神不定"}))
L[22] = dict(voice=VV, bgm="folk", context="描绘晚霞中变幻的火烧云，明快、惊奇、充满童趣",
             roles={"老头儿": {"voice": M191, "context": "乐呵呵的老人"}, "乘凉的人": {"voice": RY, "context": "风趣"}},
             quotes=Q(["老头儿", "乘凉的人"], {0: "笑呵呵", 1: "打趣"}),
             sent_style=ss({8: "惊叹", 10: "兴致勃勃", 12: "惊奇", 15: "惋惜", 16: "惊奇", 19: "惊奇", 23: "惋惜", 24: {"context": "轻轻的惋惜", "rate": "-4%"}}))
L[23] = dict(voice=ZX, bgm="solemn", context="描绘暴风雨来临前的景象，压抑、紧张、步步逼近",
             sent_style=ss({0: "沉闷", 5: "紧张", 7: {"context": "屏息、低沉", "rate": "-4%"}, 10: "压低声音", 11: "压低声音",
                            12: "骤然", 14: "清新", 18: "寂静", 19: "有力、震撼"}))
L[24] = dict(voice=VV, bgm="folk", context="发现世界之美，明亮、亲切、充满惊喜",
             sent_style=ss({0: "惊喜", 1: "引领", 8: "轻柔、梦幻", 9: "引领", 10: "惊奇", 20: {"context": "真诚、意味深长", "rate": "-4%"}}),
             tts_replace={"劲吹": "竞吹"})
_C = ["顾客", "裁缝", "裁缝", "裁缝", "顾客", "裁缝", "顾客", "裁缝", "裁缝", "顾客", "裁缝", "顾客", "裁缝", "顾客", "顾客", "顾客",
      "裁缝", "裁缝", "顾客", "裁缝", "裁缝", "顾客", "裁缝", "顾客", "裁缝", "裁缝", "顾客", "裁缝", "裁缝", "裁缝", "裁缝"]
L[25] = dict(voice=VV, bgm="playful", context="讲幽默的童话故事，轻松、风趣",
             roles={"裁缝": {"voice": YB, "context": "慢性子，慢条斯理、不紧不慢", "rate": "-6%"}, "顾客": {"voice": RY, "context": "性子急、嗓门大"}},
             quotes=Q(_C, {4: "跳起来、惊叫", 6: "不耐烦", 9: "纳闷", 13: "得意", 18: "央求", 21: "央求", 23: "不管不顾",
                           26: "感动", 29: "提醒、慢悠悠"}),
             sent_style=ss({31: "泄气", 36: {"context": "惊讶、恼怒"}}),
             tts_replace={"夹袄": "颊袄"})
L[26] = dict(voice=VV, bgm="playful", context="讲民间故事，生动、风趣，紧张又好笑",
             roles={"老公公": {"voice": M191, "context": "老公公"}, "老婆婆": {"voice": POPO, "context": "老婆婆"},
                    "老虎": {"voice": YB, "context": "粗声粗气的老虎"}, "贼": {"voice": RY, "context": "鬼鬼祟祟的贼"}},
             quotes=Q(["老公公", "老婆婆", "老虎", "贼", "老虎", "贼", "老虎", "贼", "老虎", "贼", "贼", "老虎", "老虎"],
                      {0: "疑惑", 1: "叹气", 2: "害怕、犯嘀咕", 3: "害怕、犯嘀咕", 4: "惊恐", 5: "惊恐", 8: "庆幸",
                       9: "庆幸", 10: "绝望、惊恐", 11: "绝望、惊恐", 12: "和贼一齐惊恐地大喊"}),
             sent_style=ss({11: "惊慌", 13: "惊慌", 26: "加重", 37: "安稳、轻松", 39: "无奈、好笑"}),
             tts_replace={"驴圈": "驴倦"})
L[27] = dict(voice=VV, bgm="playful", context="讲民间故事，生动、风趣，赞美机智勇敢的枣核",
             roles={"枣核": {"voice": TONG, "context": "机灵、勇敢的小不点儿"}, "爹": {"voice": M191, "context": "庄稼汉"},
                    "娘": {"voice": MAMA, "context": "慈爱"}, "村民": {"voice": RY, "context": "庄稼人"},
                    "衙役": {"voice": SN, "context": "衙役"}, "县官": {"voice": YB, "context": "蛮横的县官"}},
             quotes=Q(["爹", None, "爹", "娘", "枣核", "枣核", "村民", "枣核", "枣核", "衙役", "枣核", "衙役", "枣核", "县官", "县官", "县官",
                       "县官", "县官"],
                      {0: "叹气、盼望", 2: "叹气", 3: "发愁", 4: "自信", 5: "胸有成竹", 6: "不信、嘲笑", 7: "平静",
                       8: "大声吆喝", 9: "惊慌", 10: "大声吆喝", 11: "困倦、不耐烦", 12: "理直气壮", 13: "气急败坏",
                       14: "恼火", 15: "拍桌、气势汹汹", 16: "暴怒", 17: "急喊"}),
             sent_style=ss({2: "惊喜", 10: "欢喜", 32: "得意", 37: "俏皮", 40: "痛快"}),
             tts_replace={"不见长": "不见涨"})

TARGET = -8  # 三年级旁白（用户定：放慢，低年级 -6%~-8%）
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
    cfg = {"subject": "语文", "edition": "统编版", "volume": "三年级下册", "lesson_no": n, "unit": U[str(n)],
           "voice": VV, "rate": "+0%", "pitch": "+0Hz", "read_title": True, "read_author": False, "subtitle_max_chars": 12,
           "timing": {"intro": 2.0, "after_title": 2.0, "gap_sentence": 1.2, "gap_paragraph": 1.8, "outro": 6.5, "extra_pause_before": {}},
           "shots_note": "写实 AI 版镜头写在 shots.json。", "bgm": "folk", "sfx": []}
    cfg.update(L[n])
    shift_rates(cfg, cfg.pop("target", TARGET))
    if "quotes" in cfg:
        q = count_quotes(d)
        assert q == len(cfg["quotes"]), (n, q, len(cfg["quotes"]))
    json.dump(cfg, open(d + "script.json", "w"), ensure_ascii=False, indent=2)
    print("ok", n, os.path.basename(d[:-1]), cfg["rate"])
for n in (map(int, sys.argv[1:]) if sys.argv[1:] else sorted(L)): make(n)
