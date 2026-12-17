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
MENG, WRMM = V("female_mengyatou"), V("female_wenroumama")
L[1] = dict(voice=M191, bgm="poetic", context="吟诵宋代田园古诗，有韵律、有意境，恬淡亲切", recite={"style": "poem"},
            sent_style=ss({1: "勤劳、恬淡", 2: {"context": "喜爱、风趣", "rate": "-2%"}, 4: "童趣、轻快",
                           5: {"context": "清脆、惊喜", "rate": "+2%"}, 7: {"context": "悠远、宁静", "rate": "-4%"},
                           8: {"context": "悠闲、自在", "rate": "-4%"}}),
            tts_replace={"当银钲": "荡银征", "满陂": "满杯"})
L[2] = dict(voice=VV, bgm="playful", context="成年后回忆童年在祖父园子里的生活，天真、自在、充满怀念",
            roles={"祖父": {"voice": YB, "context": "慈祥的老祖父，笑呵呵"}, "我": {"voice": MENG, "context": "四五岁的小女孩，天真"}},
            quotes=[None, {"role": "祖父", "context": "故意逗孩子"}, {"role": "我", "context": "理直气壮"},
                    {"role": "祖父", "context": "笑着反问"}, {"role": "我", "context": "认真"}, {"role": "我", "context": "不服气"},
                    {"role": "我", "context": "不服气、理直气壮"}, {"role": "我", "context": "欢快地大喊"}],
            sent_style=ss({6: "明亮、欢快", 39: "开阔、明亮", 47: {"context": "自由、舒展", "rate": "-4%"},
                           48: {"context": "自由、舒展", "rate": "-4%"}, 55: "俏皮", 56: {"context": "悠远", "rate": "-6%"},
                           59: {"context": "温馨、安宁、渐渐放轻", "rate": "-8%"}}),
            tts_replace={"黄瓜长大": "黄瓜涨大", "长多高": "涨多高", "长上天": "涨上天", "下了种": "下了肿", "菜种": "菜肿"})
L[3] = dict(voice=YB, bgm="folk", context="年事已高的老学者回忆故乡，深情、舒缓、带着浓浓的思乡之情",
            sent_style=ss({0: {"context": "娓娓道来", "rate": "-4%"}, 7: "恍然大悟", 16: {"context": "宁静、陶醉", "rate": "-4%"},
                           19: {"context": "梦幻、轻柔", "rate": "-6%"}, 28: {"context": "深情呼唤", "rate": "-8%"},
                           33: "深沉、眷恋", 34: {"context": "深情感叹、余韵悠长", "rate": "-10%"}}),
            tts_replace={"胜数": "胜暑", "斗牛": "抖牛", "去粘": "去沾", "诗兴": "诗幸", "只待了": "只呆了", "济南待": "济南呆"})
L[4] = dict(voice=ZX, bgm="poetic", context="回忆外祖父，深情、怀念，带着淡淡的忧伤",
            roles={"外祖父": {"voice": YB, "context": "年迈的华侨老人，慈祥而深沉"}, "我": {"voice": MENG, "context": "五岁小女孩，天真"},
                   "母亲": {"voice": WRMM, "context": "温柔的母亲"}},
            quotes=[None, None, None, {"role": "我", "context": "拍手笑，天真"}, {"role": "外祖父", "context": "叹息、伤感"},
                    {"role": "外祖父", "context": "严厉训斥"}, {"role": "母亲", "context": "郑重、带着期盼"},
                    {"role": "我", "context": "疑惑"}, {"role": "母亲", "context": "深情"}, {"role": "我", "context": "担心"},
                    {"role": "母亲", "context": "迟疑、难过"}, {"role": "我", "context": "恳求"}, {"role": "我", "context": "惊讶"},
                    {"role": "外祖父", "context": "郑重、深情、语重心长", "rate": "-4%"}],
            sent_style=ss({0: {"context": "深情、怀念", "rate": "-6%"}, 25: "伤感", 31: "心酸",
                           33: {"context": "动情", "rate": "-4%"}, 35: {"context": "深情、激动", "rate": "-8%"}}),
            tts_replace={"老干虬枝": "老赣虬枝", "撩乱": "辽乱"})
L[5] = dict(voice=ZX, bgm="solemn", context="讲述三国故事，生动、有悬念，节奏张弛有度",
            roles={"周瑜": {"voice": SN, "context": "年轻的东吴都督，心怀妒忌、暗藏心机"},
                   "诸葛亮": {"voice": RY, "context": "足智多谋，从容镇定"},
                   "鲁肃": {"voice": YB, "context": "忠厚老实，替人着急"},
                   "曹操": {"voice": M191, "context": "多疑、威严"},
                   "军士": {"voice": M191, "context": "众军士齐声高喊，得意"}},
            quotes=["周瑜", "诸葛亮", "周瑜", "诸葛亮", {"role": "周瑜", "context": "试探"}, "诸葛亮", "周瑜",
                    {"role": "诸葛亮", "context": "胸有成竹"}, {"role": "周瑜", "context": "故作严肃"}, {"role": "诸葛亮", "context": "坚定"},
                    "诸葛亮", {"role": "鲁肃", "context": "担心"}, {"role": "周瑜", "context": "得意、阴险"}, "诸葛亮",
                    {"role": "鲁肃", "context": "为难"}, "诸葛亮", {"role": "周瑜", "context": "疑惑"}, "鲁肃",
                    {"role": "诸葛亮", "context": "神秘"}, "鲁肃", {"role": "诸葛亮", "context": "神秘、从容"},
                    {"role": "鲁肃", "context": "吃惊、紧张"}, {"role": "诸葛亮", "context": "笑着，悠闲"}, "曹操", "军士",
                    {"role": "周瑜", "context": "大吃一惊、长叹、心服口服", "rate": "-6%"}],
            sent_style=ss({0: "点明矛盾，略带悬念", 32: {"context": "神秘、紧张", "rate": "-4%"}, 39: "紧张、激烈",
                           42: "惊喜", 46: "畅快、自豪"}),
            tts_replace={"朝北岸": "潮北岸", "头朝西": "头潮西", "尾朝东": "尾潮东", "头朝东": "头潮东", "尾朝西": "尾潮西",
                         "朝江中": "潮江中", "朝他们": "潮他们", "上了当": "上了荡"})
L[6] = dict(voice=M191, bgm="solemn", context="像说书人一样讲水浒故事，生动、有气势，打虎一段紧张激烈",
            roles={"武松": {"voice": YB, "context": "豪爽的好汉，粗声大气"},
                   "酒家": {"voice": RY, "context": "乡村酒店的店家，热心、着急"}},
            quotes=[None, "武松", "武松", "酒家", "武松", "武松", {"role": "武松", "context": "敲桌子，不满"}, "酒家", "武松",
                    "酒家", {"role": "武松", "context": "奇怪"}, "武松", {"role": "酒家", "context": "耐心解释"}, "武松", "酒家",
                    {"role": "武松", "context": "笑，不以为然"}, "酒家", {"role": "武松", "context": "不耐烦"},
                    {"role": "武松", "context": "痛快、赞叹"}, {"role": "酒家", "context": "劝阻"}, {"role": "武松", "context": "不耐烦"},
                    "武松", "武松", "酒家", "武松", "酒家", "武松", {"role": "酒家", "context": "担心"},
                    {"role": "武松", "context": "豪迈"}, "武松", {"role": "武松", "context": "得意地笑"},
                    {"role": "酒家", "context": "着急地大喊"}, {"role": "武松", "context": "不耐烦"}, {"role": "酒家", "context": "着急"},
                    "武松", {"role": "酒家", "context": "着急、恳切地劝告"}, {"role": "武松", "context": "笑，满不在乎"},
                    {"role": "酒家", "context": "恳切"}, {"role": "武松", "context": "怀疑、粗声"}, {"role": "酒家", "context": "委屈、生气"},
                    None, {"role": "武松", "context": "笑，不以为然"}, None, {"role": "武松", "context": "犹豫、自语"},
                    {"role": "武松", "context": "下定决心"}, {"role": "武松", "context": "自言自语、满不在乎"},
                    {"role": "武松", "context": "大吃一惊"}, {"role": "武松", "context": "累极、喘息"},
                    {"role": "武松", "context": "疲惫、谨慎", "rate": "-4%"}],
            sent_style=ss({62: {"context": "宣读官府告示，郑重", "rate": "-4%"}, 72: "渐渐紧张", 73: {"context": "突然、紧张", "rate": "+2%"},
                           78: {"context": "紧张、激烈", "rate": "+2%"}, 81: {"context": "惊心动魄", "rate": "+2%"},
                           98: {"context": "激烈、有力", "rate": "+2%"}, 100: "豪迈、赞叹", 105: "疲惫", 107: {"context": "疲惫、缓慢", "rate": "-6%"}}),
            tts_replace={"恁地": "嫩地", "甚么": "什么", "那里": "哪里", "那得": "哪得", "绰了": "抄了", "折做": "舌做",
                         "血泊": "血坡", "挨下": "捱下", "醇醲": "醇浓", "见今": "现今", "酒兴": "酒幸", "倒竖": "到竖",
                         "倒落得": "到落得", "不着": "不招"})
L[7] = dict(voice=M191, bgm="playful", context="讲《西游记》古典神话，生动、有趣、有说书味",
            roles={"石猴": {"voice": SN, "context": "机灵、勇敢的石猴，活泼"}, "众猴": {"voice": TONG, "context": "一群猴子七嘴八舌，兴奋"}},
            quotes=[None, "众猴", {"role": "众猴", "context": "拍手叫好"}, "众猴", {"role": "石猴", "context": "高声应答，勇敢"},
                    None, {"role": "石猴", "context": "得意、兴奋"}, {"role": "众猴", "context": "好奇地追问"},
                    {"role": "石猴", "context": "兴奋地描述"}, "众猴", {"role": "石猴", "context": "得意地笑"},
                    {"role": "众猴", "context": "欢喜"}, {"role": "石猴", "context": "招呼大家"},
                    {"role": "石猴", "context": "端坐，有理有据、带点得意"}, {"role": "众猴", "context": "齐声礼拜"}, None],
            sent_style=ss({6: "神奇", 19: "惊奇", 24: "惊喜", 35: "热闹、顽皮", 39: {"context": "豪迈、收束", "rate": "-4%"}}),
            tts_replace={})
L[8] = dict(voice=M191, bgm="playful", context="讲《红楼梦》放风筝的趣事，轻快、热闹、有古典韵味",
            roles={"丫头": {"voice": MENG, "context": "小丫头，伶俐"}, "宝玉": {"voice": SN, "context": "贵公子少年，兴致勃勃"},
                   "紫鹃": {"voice": MENG, "context": "爽快的丫鬟"}, "探春": {"voice": ZX, "context": "爽利的小姐"},
                   "黛玉": {"voice": VV, "context": "聪慧的小姐，俏皮"}, "宝琴": {"voice": MENG, "context": "天真的小姐"},
                   "宝钗": {"voice": WRMM, "context": "温和端庄的小姐"}, "众人": {"voice": VV, "context": "众人一起说，热闹"}},
            quotes=["丫头", {"role": "丫头", "context": "笑着"}, "宝玉", {"role": "紫鹃", "context": "笑着打趣"}, "探春",
                    {"role": "黛玉", "context": "笑着"}, {"role": "宝琴", "context": "笑着"}, {"role": "宝钗", "context": "笑着"},
                    "宝玉", {"role": "丫头", "context": "笑着"}, {"role": "宝玉", "context": "遗憾"}, {"role": "探春", "context": "笑着打趣"},
                    "宝玉", "丫头", {"role": "宝玉", "context": "欢喜"}, {"role": "宝玉", "context": "气急"},
                    {"role": "黛玉", "context": "笑着劝"}, None, "众人", {"role": "众人", "context": "仰面赞叹"}],
            sent_style=ss({0: "突然", 7: "热闹、欢快", 23: "好笑", 28: "轻快", 32: {"context": "悠远、渐远", "rate": "-6%"}}),
            tts_replace={"籰子": "越子", "飘飘飖飖": "飘飘摇摇"})
L[9] = dict(voice=M191, bgm="solemn", context="吟诵爱国古诗，有韵律，豪迈而深沉", recite={"style": "poem"},
            sent_style=ss({1: {"context": "苍茫、悲壮", "rate": "-4%"}, 2: {"context": "豪迈、坚定"}, 4: {"context": "雄浑、壮阔"},
                           5: {"context": "悲愤、沉痛", "rate": "-6%"}, 7: {"context": "惊喜、激动"}, 8: {"context": "狂喜"},
                           9: {"context": "欢快、豪放"}, 10: {"context": "急切、畅快", "rate": "+2%"}}),
            tts_replace={"漫卷": "漫捲"})
L[10] = dict(voice=M191, bgm="solemn", context="讲述毛主席失去爱子的经过，深沉、克制、庄重",
             roles={"毛主席": {"voice": YB, "context": "悲痛而克制的父亲、伟人，低沉"}, "秘书": {"voice": RY, "context": "小心、轻声"}},
             quotes=[{"role": "毛主席", "context": "喃喃自语、悲痛"}, "秘书", {"role": "秘书", "context": "轻声"},
                     {"role": "毛主席", "context": "内心独白、悲痛"}, {"role": "毛主席", "context": "若有所思、沉痛而坚定", "rate": "-6%"}],
             sent_style=ss({0: "小节序号，平稳", 3: "宣读电报，平静克制", 4: "宣读电报，平静克制", 5: "宣读电报，平静克制",
                            6: "宣读电报，平静克制", 16: "小节序号，平稳", 21: "悲痛", 30: {"context": "沉痛、动情", "rate": "-6%"},
                            31: {"context": "庄严、深沉", "rate": "-12%"}}),
             tts_replace={"长子": "涨子", "尸还": "尸环"})
L[11] = dict(voice=ZX, bgm="solemn", context="讲述刘伯承手术的故事，紧张、庄重，充满敬意",
             roles={"沃克": {"voice": YB, "context": "德国医生，起初冷淡傲慢"}, "刘伯承": {"voice": RY, "context": "年轻军人，平静、镇定"}},
             quotes=[{"role": "沃克", "context": "冷冷地"}, "刘伯承", {"role": "沃克", "context": "冷淡"}, "刘伯承",
                     {"role": "沃克", "context": "冷淡"}, "刘伯承", {"role": "沃克", "context": "冷冷地审问"}, "刘伯承",
                     {"role": "沃克", "context": "一针见血、肯定"}, {"role": "沃克", "context": "肯定"},
                     {"role": "刘伯承", "context": "微笑、从容"}, {"role": "沃克", "context": "柔和"},
                     {"role": "沃克", "context": "生气"}, {"role": "刘伯承", "context": "平静而坚定"},
                     {"role": "沃克", "context": "惊愕、口吃"}, {"role": "刘伯承", "context": "平静"},
                     {"role": "沃克", "context": "紧张"}, {"role": "沃克", "context": "由衷、松了口气"},
                     {"role": "刘伯承", "context": "虚弱、勉强一笑"}, {"role": "沃克", "context": "吃惊、不相信"},
                     {"role": "刘伯承", "context": "虚弱而清楚"}, {"role": "沃克", "context": "惊呆、激动地大声赞叹"},
                     {"role": "刘伯承", "context": "谦逊"}, {"role": "沃克", "context": "慈祥、郑重"}, {"role": "刘伯承", "context": "平静"},
                     {"role": "沃克", "context": "肃然起敬"}],
             sent_style=ss({20: "紧张", 22: {"context": "紧张、沉重", "rate": "-4%"}, 23: "震撼"}),
             tts_replace={})
L[12] = dict(voice=M191, bgm="solemn", context="方志敏狱中自述，坦荡、坚定、乐观，带着革命者的自豪",
             roles={"我": {"voice": M191, "context": "淡定、坦荡"}, "兵士甲": {"voice": YB, "context": "凶恶的国民党兵"},
                    "兵士乙": {"voice": RY, "context": "贪财的国民党兵"}, "兵士们": {"voice": YB, "context": "失望又凶狠地命令"}},
             quotes=[{"role": "兵士甲", "context": "凶恶地威吓"}, {"role": "我", "context": "微笑着，淡定、轻蔑"},
                     {"role": "兵士甲", "context": "不相信"}, "兵士乙", {"role": "我", "context": "坦荡、坚定"}, "兵士们", None],
             sent_style=ss({5: "自豪", 21: "略带讽刺", 29: "幽默、讽刺", 30: {"context": "坚定、豪迈", "rate": "-6%"},
                            31: {"context": "落款，平稳", "rate": "-4%"}}),
             tts_replace={"威吓": "威赫"})
L[13] = dict(voice=M191, bgm="playful", context="朗读三段人物描写，生动、传神，富有画面感",
             roles={"小嘎子": {"voice": TONG, "context": "机灵好胜的男孩"}, "小胖墩儿": {"voice": SN, "context": "憨厚结实的男孩"},
                    "大侄子": {"voice": RY, "context": "试探地问"}, "二侄子": {"voice": SN, "context": "试探地问"},
                    "奶妈": {"voice": WRMM, "context": "插嘴"}, "赵氏": {"voice": ZX, "context": "抹着眼泪，体贴"}},
             quotes=["小嘎子", {"role": "小胖墩儿", "context": "惊喜"}, {"role": "小胖墩儿", "context": "叉着腰，挑战"}, None, None, None,
                     "大侄子", "二侄子", "奶妈", "赵氏"],
             sent_style=ss({0: "小标题，平稳", 11: "幽默", 12: "小标题，平稳", 18: "憨、有趣", 26: "小标题，平稳",
                            43: {"context": "讽刺、收束", "rate": "-6%"}}),
             tts_replace={"鹐架": "牵架", "系住": "记住", "的的溜圆": "滴滴溜圆", "挑掉": "窕掉", "倒着立": "到着立", "监生": "鉴生"})
L[14] = dict(voice=YB, bgm="playful", context="讲天津卫的奇人刷子李，幽默、利落、带点悬念",
             roles={"刷子李": {"voice": M191, "context": "手艺高超的老师傅，沉稳、得意"}},
             quotes=[{"role": "刷子李", "context": "不紧不慢、带笑"}, {"role": "刷子李", "context": "笑着，语重心长"}],
             sent_style=ss({3: "笃定", 33: "惊讶", 34: "失望", 37: "惊奇", 38: "恍然大悟", 42: {"context": "感慨", "rate": "-6%"}}),
             tts_replace={"这一行": "这一杭", "行外": "杭外", "行内": "杭内"})
L[15] = dict(voice=M191, bgm="poetic", context="诵读古文寓言，从容、有韵味", recite={"style": "prose"},
             roles={"楚人": {"voice": YB, "context": "得意地吆喝夸耀"}, "或人": {"voice": RY, "context": "一针见血地反问"}},
             quotes=["楚人", "楚人", "或人"],
             sent_style=ss({3: "尴尬", 4: {"context": "说理、意味深长", "rate": "-6%"}}),
             tts_replace={"鬻盾": "玉盾", "夫不": "扶不", "能应": "能映"})
L[16] = dict(voice=VV, bgm="playful", context="讲述田忌赛马的故事，清楚、生动，有悬念",
             roles={"孙膑": {"voice": RY, "context": "足智多谋，胸有成竹"}, "田忌": {"voice": YB, "context": "将军，疑惑"},
                    "齐威王": {"voice": M191, "context": "国君，好奇"}},
             quotes=["孙膑", {"role": "田忌", "context": "疑惑"}, {"role": "孙膑", "context": "笃定"}, {"role": "田忌", "context": "不明白"},
                     {"role": "孙膑", "context": "胸有成竹"}, {"role": "齐威王", "context": "好奇"}],
             sent_style=ss({11: "紧张、热烈", 14: "紧张", 18: "从容", 20: "满意", 22: {"context": "喜悦", "rate": "-4%"}}),
             tts_replace={})
L[17] = dict(voice=ZX, bgm="playful", context="讲述惊险的跳水故事，前半轻松，后半紧张",
             roles={"孩子": {"voice": TONG, "context": "十一二岁男孩，气急"}, "船长": {"voice": YB, "context": "果断、急切地大喊"}},
             quotes=["孩子", "船长", "船长", "船长"],
             sent_style=ss({17: "紧张", 18: {"context": "紧张、屏息", "rate": "-4%"}, 19: "紧张", 22: "紧张",
                            28: "紧张", 30: {"context": "紧张、焦急", "rate": "-4%"}, 31: {"context": "如释重负", "rate": "-6%"}}),
             tts_replace={})
L[18] = dict(voice=ZX, bgm="folk", context="描绘水城威尼斯，舒缓、优美、充满异国情调",
             sent_style=ss({2: "赞美", 11: "轻快、兴奋", 16: "热闹", 18: {"context": "宁静", "rate": "-6%"},
                            20: {"context": "静谧、渐渐轻下来", "rate": "-10%"}}),
             tts_replace={})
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
