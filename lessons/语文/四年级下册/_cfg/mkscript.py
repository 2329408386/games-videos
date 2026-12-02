"""四下 script.json 生成器：BASE + 每课 L[n] 覆盖。用法 python3 mkscript.py [课号...]
语速：四年级旁白统一 -12%，古诗/文言 -15%（用户 2026-11-24 要求放慢）；各句/角色/台词 rate 随旁白同幅平移。"""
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
POEM = dict(target=-15, recite={"style": "poem"}, bgm="poetic")
L = {}
L[1] = dict(voice=YB, context="吟诵田园古诗词，恬淡、明快、有韵律", **POEM,
            sent_style=ss({1: "明丽、恬淡", 2: {"context": "悠闲、宁静", "rate": "-4%"}, 4: "清新", 5: "轻快、童趣", 8: "温和、亲切",
                           10: {"context": "喜爱、童趣、余韵", "rate": "-4%"}}),
            tts_replace={"杂兴": "杂幸", "清平乐": "清平月", "亡赖": "无赖"})
L[2] = dict(voice=VV, bgm="folk", context="描绘乡下人家的田园风光，亲切、恬静、充满喜爱",
            sent_style=ss({2: "风趣、喜爱", 5: "惊喜", 13: "舒展、惬意", 14: {"context": "赞美", "rate": "-4%"}, 16: "轻柔、模仿虫鸣",
                           18: {"context": "由衷赞美", "rate": "-5%"}}))
L[3] = dict(voice=ZX, bgm="folk", context="回忆童年的天窗，亲切、富有想象，带着孩子的渴望",
            sent_style=ss({5: "大人喊孩子", 7: "感慨", 10: "兴奋", 13: "欣喜、神秘", 16: "神往", 18: {"context": "赞叹、郑重", "rate": "-4%"}}),
            tts_replace={"慰藉": "慰借"})
L[4] = dict(voice=VV, bgm="folk", context="散文诗，轻盈、明丽、像流水一样抒情",
            sent_style=ss({0: "轻柔、好奇", 1: "轻柔、好奇", 2: {"context": "惊喜、欢呼"}, 5: "抒情", 9: "抒情", 13: {"context": "陶醉", "rate": "-5%"}}))
L[5] = dict(voice=ZX, bgm="folk", context="讲述琥珀形成的科学故事，娓娓道来，富有想象",
            roles={"孩子": {"voice": TONG, "context": "惊喜的小男孩"}, "爸爸": {"voice": M191, "context": "渔民爸爸"}},
            quotes=Q(["孩子", "孩子", "爸爸", "爸爸"], {0: "惊喜、大喊", 1: "好奇", 2: "仔细端详后", 3: "高兴、惊奇"}),
            sent_style=ss({0: {"context": "讲故事、神秘", "rate": "-4%"}, 12: "紧张", 13: "惊险", 16: "惋惜", 18: "悠远",
                           24: "郑重", 35: "感慨"}),
            tts_replace={"重重包裹": "虫虫包裹"})
L[6] = dict(voice=RY, bgm="folk", context="科普讲解恐龙飞向蓝天，清晰、好奇、带着惊叹",
            sent_style=ss({2: "揭示", 6: "欣喜", 8: "设问", 9: "邀请、兴奋", 26: {"context": "赞叹", "rate": "-4%"}}))
L[7] = dict(voice=RY, bgm="playful", context="科普讲解纳米技术，清晰、亲切、带着对未来的憧憬",
            sent_style=ss({2: "设问", 5: "形象、惊奇", 8: "肯定", 10: "憧憬", 15: "憧憬", 18: "展望"}))
L[8] = dict(voice=M191, bgm="solemn", context="讲述中国航天的发展历程，庄重、自豪、激昂",
            sent_style=ss({0: "深情", 7: "敬佩", 12: "激动、自豪", 16: "激昂", 17: "壮美", 20: {"context": "自豪、庄严", "rate": "-4%"},
                           24: {"context": "自豪", "rate": "-4%"}}))
L[9] = dict(voice=ZX, bgm="poetic", target=-15, context="朗诵冰心的小诗，温柔、深情，怀念母亲和大海",
            sent_style=ss({1: "温柔回忆", 3: "深情呼唤", 8: "深情呼唤", 10: {"context": "依恋、温柔", "rate": "-4%"}}))
L[10] = dict(voice=VV, bgm="folk", context="朗诵现代诗《绿》，充满惊喜，富有节奏和画面感",
             sent_style=ss({0: "惊奇", 1: "赞叹", 3: "节奏分明", 4: "轻柔", 5: {"context": "灵动、舒展", "rate": "-4%"}}))
L[11] = dict(voice=ZX, bgm="poetic", target=-15, context="朗诵《白桦》，宁静、纯洁、优美",
             sent_style=ss({0: "宁静", 3: {"context": "柔美", "rate": "-4%"}}),
             tts_replace={"抹一层": "末一层"})
L[12] = dict(voice=VV, bgm="folk", context="朗诵雨后天晴的小诗，清新、轻快、邀请人去散步",
             sent_style=ss({0: "清新、邀请", 4: "轻盈", 5: "欢快、邀请", 6: {"context": "悠然", "rate": "-4%"}}),
             tts_replace={"曝着": "瀑着"})
L[13] = dict(voice=YB, bgm="playful", context="老舍写猫，风趣、亲切、满怀喜爱",
             sent_style=ss({0: "风趣", 6: "认真、好笑", 11: "好笑", 14: "喜爱", 17: "好笑", 21: "幽默", 23: {"context": "喜爱", "rate": "-4%"}}),
             tts_replace={"屏息": "丙息"})
L[14] = dict(voice=YB, bgm="folk", context="老舍写母鸡，先嫌弃后敬佩，感情转变自然",
             sent_style=ss({0: "嫌弃", 1: "厌烦", 7: "转折、郑重", 19: "敬佩", 20: "敬佩", 21: {"context": "深情、郑重", "rate": "-5%"},
                           22: {"context": "感慨", "rate": "-4%"}}),
             tts_replace={"一撮儿毛": "一左儿毛"})
L[15] = dict(voice=YB, bgm="playful", context="丰子恺写白鹅，幽默风趣，带着喜爱",
             sent_style=ss({2: "赞叹、好笑", 8: "幽默", 13: "好笑", 25: "幽默", 27: "幽默", 33: {"context": "风趣", "rate": "-4%"}}),
             tts_replace={"引吭": "引航", "窥伺": "窥四"})
L[16] = dict(voice=ZX, bgm="folk", context="巴金描写海上日出，细致、宁静，越来越赞叹",
             sent_style=ss({5: "期待", 6: "努力、激动", 7: "惊叹", 13: "赞叹", 14: {"context": "由衷赞叹", "rate": "-5%"}}),
             tts_replace={"负着重荷": "负着重贺", "重围": "虫围"})
L[17] = dict(voice=RY, bgm="folk", context="叶圣陶记游双龙洞，平实、清新，带着新奇",
             sent_style=ss({6: "明艳", 12: "惊奇", 18: "风趣", 21: "紧张", 25: "神秘", 31: "赞叹"}),
             tts_replace={"系着绳子": "记着绳子"})
L[18] = dict(voice=M191, bgm="poetic", target=-15, context="诵读文言文，古朴、节奏分明", recite={"style": "prose"},
             sent_style=ss({2: "敬佩", 7: "平和、坚定", 8: {"context": "意味深长", "rate": "-4%"}}),
             tts_replace={"盛数十": "承数十"})
_YL = ["铁头", "爸爸", None, "女老师", "孩子们", "爸爸", "雨来", "爸爸", "爸爸", "妈妈", "爸爸", "雨来", "李大叔", "鬼子", "军官", "军官",
       "雨来", "军官", "军官", "雨来", "雨来", "军官", "军官", "军官", "雨来", None, "雨来", "军官", "老人们", "老人们", None, None, "铁头",
       "雨来", None, None]
L[19] = dict(voice=VV, bgm="solemn", context="讲述抗日小英雄雨来的故事，前段活泼风趣，后段紧张、悲壮，结尾惊喜",
             roles={"雨来": {"voice": SN, "context": "十二岁机灵勇敢的男孩"}, "铁头": {"voice": TONG, "context": "雨来的小伙伴"},
                    "爸爸": {"voice": M191, "context": "朴实的农民爸爸"}, "妈妈": {"voice": MAMA, "context": "农村妈妈"},
                    "女老师": {"voice": ZX, "context": "夜校女老师，一字一句"}, "孩子们": {"voice": MENG, "context": "孩子们齐声轻轻跟读"},
                    "李大叔": {"voice": YB, "context": "沉着的交通员"}, "鬼子": {"voice": RY, "context": "凶狠"},
                    "军官": {"voice": RY, "context": "阴险的鬼子军官"}, "老人们": {"voice": POPO, "context": "含泪"}},
             quotes=Q(_YL, {0: "压低声音又急切地喊", 1: "商量", 3: {"context": "一字一句、郑重", "rate": "-8%"}, 4: {"context": "一字一顿", "rate": "-10%"},
                            5: "严肃", 6: "关切", 7: "温和", 11: "惊讶", 12: "急促、低声", 13: "厉声", 14: "凶狠", 15: "逼问",
                            16: "倔强", 17: "假装温和", 18: "假装和气、诱骗", 19: "嘟囔、装糊涂", 20: "紧张地想", 21: "利诱", 22: "利诱",
                            23: "压着火气", 24: "坚定", 26: {"context": "咬着牙、坚强不屈", "rate": "-5%"}, 27: "暴怒、嚎叫",
                            28: {"context": "含泪、哽咽", "rate": "-8%"}, 29: {"context": "含泪、敬佩", "rate": "-8%"}, 32: "惊喜、大喊",
                            33: "调皮、若无其事"}),
             sent_style=ss({16: "着急", 21: "惊险", 24: "调皮", 35: {"context": "郑重", "rate": "-8%"}, 36: {"context": "郑重", "rate": "-8%"},
                           99: "惊恐", 108: "悲愤", 109: {"context": "悲壮、郑重", "rate": "-10%"}, 110: {"context": "悲壮、郑重", "rate": "-10%"},
                           117: "沉痛", 130: "悲痛", 141: "惊喜", 142: "欢呼", 144: {"context": "自豪", "rate": "-4%"}}),
             tts_replace={"背着一杆": "杯着一杆"})
_NZ = ["保姆", None, "他", None, "他", None, None, None, "他", "他", "他", None, "他", None, "他", "他", "他", None, "姐姐"]
L[20] = dict(voice=ZX, bgm="playful", context="王安忆写小外甥，亲切、幽默，带着欣赏和疼爱",
             roles={"保姆": {"voice": MAMA, "context": "上海保姆"}, "他": {"voice": TONG, "context": "两三岁的小男孩，认真又倔强"},
                    "姐姐": {"voice": VV, "context": "妈妈"}},
             quotes=Q(_NZ, {0: "夸奖", 2: "认真、天真", 4: "小心翼翼", 8: "倔强", 9: "认真叮嘱", 10: "紧张、结结巴巴", 12: "坚决",
                            14: "干脆", 15: "委屈", 16: "着急", 18: "果断"}),
             sent_style=ss({0: "自豪", 22: "好笑、抱歉", 47: "忍住、欣慰", 52: "好笑", 71: "赞赏", 72: "自豪",
                           73: {"context": "感慨、珍惜", "rate": "-5%"}}))
L[21] = dict(voice=ZX, bgm="folk", context="曹文轩笔下的青铜卖芦花鞋，温暖、细腻，结尾感人",
             roles={"葵花": {"voice": MENG, "context": "妹妹，天真"}, "奶奶": {"voice": POPO, "context": "疼孙子的奶奶"},
                    "妈妈": {"voice": MAMA, "context": "妈妈"}, "烤火人": {"voice": YB, "context": "镇上的好心人"},
                    "城里人": {"voice": RY, "context": "城里人"}, "追鞋人": {"voice": M191, "context": "城里人"}},
             quotes=Q(["葵花", "奶奶", "妈妈", "葵花", None, "妈妈", "烤火人", None, "城里人", "追鞋人", "追鞋人"],
                      {0: "欢喜", 1: "心疼", 2: "体贴", 3: "央求", 5: "疼爱、坚持", 6: "热心", 8: "欣赏", 9: "急切", 10: "喜欢、恳求"}),
             sent_style=ss({2: "温暖", 5: "兴奋", 19: "喜爱", 42: {"context": "默默祈求", "rate": "-4%"}, 63: "惊喜、不敢相信",
                           79: "温暖", 86: "释然", 87: {"context": "温暖、感动", "rate": "-8%"}}),
             tts_replace={"捋下来": "旅下来", "背着几十双": "杯着几十双", "或背着包": "或杯着包", "空闲": "控闲"})
L[22] = dict(voice=M191, context="吟诵古诗，送别的清冷、边塞的豪迈、墨梅的高洁", **POEM,
             sent_style=ss({1: "清冷、离愁", 2: {"context": "坚定、高洁", "rate": "-4%"}, 4: "紧张、夜色", 5: {"context": "豪迈", "rate": "-4%"},
                            8: {"context": "高洁、余韵", "rate": "-4%"}}),
             tts_replace={"单于": "蝉于", "轻骑": "轻寄"})
L[23] = dict(voice=M191, bgm="solemn", context="讲述黄继光英勇献身的事迹，庄重、紧张、悲壮",
             roles={"黄继光": {"voice": RY, "context": "年轻战士，坚定"}, "参谋长": {"voice": YB, "context": "营参谋长"}},
             quotes=Q(["黄继光", "参谋长", "黄继光", None], {0: "坚定、请求", 1: "信任、激动", 2: {"context": "豪迈、坚定"}}),
             sent_style=ss({6: "紧张", 18: "沉重", 21: "顽强", 24: {"context": "激动"}, 25: "激昂", 27: "有力",
                           32: {"context": "悲壮", "rate": "-6%"}, 33: "怒吼", 35: "激昂"}),
             tts_replace={"597.9": "五九七点九"})
_NM = [None] * 9 + ["船长", "船长", "洛克", "船长", "洛克", "船长", "洛克", "船长", "洛克", "船长", "大副", "船长", "大副", "船长", "船长",
                    "大副", "船长", None, "船长", None, None, "船长"]
L[24] = dict(voice=M191, bgm="solemn", context="讲述哈尔威船长舍己救人的海难故事，紧张、庄重、悲壮",
             roles={"船长": {"voice": YB, "context": "威严、镇定的船长"}, "洛克": {"voice": RY, "context": "机械师"},
                    "大副": {"voice": SN, "context": "大副"}},
             quotes=Q(_NM, {9: "大声吼、威严", 10: "简短有力", 11: "镇定", 18: "简短", 22: "沉着", 23: "坚决", 25: {"context": "严厉"},
                            27: "坚定", 30: "催促"}),
             sent_style=ss({12: "紧张、神秘", 16: "惊恐", 22: "慌乱", 27: {"context": "感慨", "rate": "-5%"}, 49: "敬仰",
                           63: {"context": "悲壮、肃穆", "rate": "-8%"}, 65: "沉痛", 68: {"context": "崇敬", "rate": "-6%"}}),
             tts_replace={"呼号": "呼豪"})
L[25] = dict(voice=RY, bgm="folk", context="画家回忆泰山挑山工，朴实、平和，带着敬佩",
             roles={"挑山工": {"voice": M191, "context": "朴实的山民"}},
             quotes=Q([None, "挑山工"], {1: "朴实、略带得意"}),
             sent_style=ss({8: "惊叹", 12: "惊奇", 22: "惊异", 28: "心悦诚服", 31: {"context": "郑重", "rate": "-5%"}}))
L[26] = dict(voice=SN, bgm="playful", context="王葆讲自己和宝葫芦的故事，调皮、风趣、口语化",
             roles={"奶奶": {"voice": POPO, "context": "慈爱的奶奶"}},
             quotes=Q([None, "奶奶", None, "奶奶", None, None, "奶奶", "奶奶", None, None, None, None, None, None],
                      {1: "哄孩子", 3: "哄", 6: "疼爱", 7: "商量"}),
             sent_style=ss({1: "神气", 4: "得意", 24: "惊讶", 26: "坚决", 38: "向往", 49: "失落", 52: {"context": "憧憬、拖长", "rate": "-4%"}}),
             tts_replace={"长得又瘦又长": "涨得又瘦又长", "长得不能再棒": "涨得不能再棒"})
L[27] = dict(voice=VV, bgm="playful", context="王尔德的童话，温暖、生动，结尾令人感动",
             roles={"孩子们": {"voice": MENG, "context": "快乐的孩子们"}, "巨人": {"voice": YB, "context": "巨人"},
                    "雪和霜": {"voice": ZX, "context": "冷冰冰、得意"}, "北风": {"voice": RY, "context": "呼啸的北风"},
                    "桃树": {"voice": MAMA, "context": "温柔的桃树"}},
             quotes=Q(["孩子们", "巨人", "巨人", "巨人", "孩子们", "雪和霜", "北风", "巨人", "巨人", "巨人", "桃树", "巨人", "巨人", "巨人"],
                      {0: "欢叫", 1: "凶狠地叱责", 2: "自私、自言自语", 3: "蛮横", 4: "怀念、惆怅", 5: "得意", 6: "得意",
                       7: "纳闷", 8: "盼望", 9: "惊喜", 10: "温柔", 11: {"context": "悔悟", "rate": "-5%"}, 12: "温和",
                       13: {"context": "年老、慈祥", "rate": "-8%"}}),
             sent_style=ss({19: "冷清", 34: "惊喜", 41: "惊喜", 49: "怜惜", 53: "心软", 60: "欣喜", 66: "欢快"}),
             tts_replace={"长满了": "涨满了"})
L[28] = dict(voice=ZX, bgm="poetic", context="安徒生童话，描绘海底世界，梦幻、优美、温柔",
             roles={"老祖母": {"voice": POPO, "context": "慈爱的老祖母"}},
             quotes=Q([None, "老祖母", "老祖母"], {1: "慈爱", 2: "慈爱、许诺"}),
             sent_style=ss({0: "梦幻", 9: "神往", 16: "喜爱", 27: "梦幻", 32: "轻柔", 49: "渴望", 53: {"context": "温柔、神往", "rate": "-4%"}}),
             tts_replace={"一打牡蛎": "一达牡蛎", "半打": "半达", "长着鲜花": "涨着鲜花", "长得非常": "涨得非常"})

TARGET = -12  # 四年级旁白（用户定：放慢，四至六年级 -12%）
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
    cfg = {"subject": "语文", "edition": "统编版", "volume": "四年级下册", "lesson_no": n, "unit": U[str(n)],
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
