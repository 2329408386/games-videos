"""六上 script.json 生成器：BASE + 每课 L[n] 覆盖。用法 python3 mkscript.py [课号...]"""
import json, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = json.load(open(f"{ROOT}/_units.json"))
V = lambda s: f"zh_{s}_uranus_bigtts"
M191, YB, VV, ZX, RY, SN = V("male_m191"), V("male_yuanboxiaoshu"), V("female_vv"), V("female_zhixingnv"), V("male_ruyaqingnian"), V("male_shaonianzixin")
def ss(d): return {str(k): (v if isinstance(v, dict) else {"context": v}) for k, v in d.items()}
L = {}
L[1] = dict(voice=ZX, rate="-2%", bgm="folk", context="明朗、舒展、满怀欣喜地描绘辽阔的草原，热情洋溢",
            sent_style=ss({2: {"context": "开阔、悠远", "rate": "-8%"}, 5: {"context": "柔美、赞叹", "rate": "-6%"},
                           17: {"context": "惊喜、热烈", "rate": "+5%"}, 20: "热烈、欢快", 26: "真挚、温暖",
                           38: {"context": "感慨", "rate": "-8%"}, 39: {"context": "依依不舍、深情悠长", "rate": "-15%"}}),
            tts_replace={"好客": "号客"})
L[2] = dict(voice=ZX, rate="-6%", bgm="folk", context="细腻、轻柔、带着淡淡的诗意和哲思",
            sent_style=ss({5: {"context": "轻柔、朦胧", "rate": "-8%"}, 15: {"context": "吟咏古人词句", "rate": "-12%"},
                           22: "恍然、轻轻的惊喜", 27: {"context": "沉思", "rate": "-10%"}, 28: {"context": "豁达、释然", "rate": "-8%"}}),
            tts_replace={"参差": "岑疵", "着了水滴": "酌了水滴"})
L[3] = dict(voice=M191, rate="-10%", bgm="poetic", context="吟诵古诗词，有韵律、有意境", recite={"style": "poem"},
            sent_style=ss({2: {"context": "空旷、孤寂", "rate": "-12%"}, 4: "有气势", 5: {"context": "雨过天晴，开阔舒畅"},
                           8: {"context": "喜悦、恬静"}, 10: {"context": "惊喜", "rate": "-6%"}}))
L[4] = dict(voice=VV, rate="-6%", bgm="folk", context="以花的口吻抒情，优美、轻盈、充满哲思",
            sent_style=ss({0: {"context": "轻柔、娓娓道来", "rate": "-8%"}, 3: "庄重、温柔", 12: "向往、明亮",
                           13: "从容、自信", 14: {"context": "意味深长", "rate": "-10%"}}),
            tts_replace={"朝露": "招露", "冠冕": "官冕"})
L[5] = dict(voice=M191, rate="-10%", bgm="solemn", context="气势磅礴、豪迈乐观地朗诵", recite={"style": "poem"},
            sent_style=ss({0: {"context": "豪迈、坚定", "rate": "-8%"}, 2: "先暖后寒，沉雄有力", 3: {"context": "喜悦、开朗、豪迈", "rate": "-12%"}}))
L[6] = dict(voice=M191, rate="-4%", bgm="solemn", context="庄严、激昂地讲述英雄的故事，充满敬意",
            roles={"马宝玉": {"voice": RY, "context": "年轻的班长，坚定果断"}},
            quotes=[{"role": "马宝玉", "context": "斩钉截铁"}, {"role": "马宝玉", "context": "大声呐喊、愤怒"},
                    {"role": "马宝玉", "context": "激动、自豪"}, None, None],
            sent_style=ss({14: {"context": "紧张、沉吟", "rate": "-8%"}, 25: "愤怒、有力", 33: {"context": "悲壮、庄严", "rate": "-8%"},
                           36: {"context": "高亢有力的呐喊", "rate": "-10%"}, 37: {"context": "高亢有力的呐喊", "rate": "-10%"},
                           38: {"context": "崇敬、激昂", "rate": "-8%"}, 39: {"context": "激昂、气壮山河", "rate": "-12%"}}))
L[7] = dict(voice=YB, rate="-2%", bgm="solemn", context="庄严、自豪、热烈地讲述新中国诞生的盛典",
            sent_style=ss({19: "激动、热烈", 25: {"context": "庄严、激动", "rate": "-8%"}, 27: {"context": "激昂、自豪"},
                           31: {"context": "庄严、自豪、一字千钧", "rate": "-12%"}, 52: "欢腾、热烈",
                           57: "绚烂、喜悦", 66: {"context": "深情、明亮", "rate": "-8%"}}))
L[8] = dict(voice=M191, rate="-4%", bgm="solemn", context="深情回忆战友，平静中饱含怀念与敬意",
            roles={"郝副营长": {"voice": RY, "context": "二十二岁的年轻英雄，憧憬未来"}},
            quotes=[None, {"role": "郝副营长", "context": "自言自语、向往"}, {"role": "郝副营长", "context": "凑近耳朵轻声问"},
                    None, {"role": "郝副营长", "context": "好奇、向往"}, {"role": "郝副营长", "context": "深情、憧憬", "rate": "-8%"}],
            sent_style=ss({30: {"context": "紧张、惊喜", "rate": "-6%"}, 33: {"context": "沉痛、崇敬", "rate": "-8%"},
                           34: {"context": "沉痛", "rate": "-10%"}, 37: {"context": "深情、哽咽", "rate": "-10%"},
                           39: {"context": "深深的怀念", "rate": "-12%"}}),
            tts_replace={"黑魆魆": "黑虚虚"})
L[9] = dict(voice=M191, rate="-4%", bgm="solemn", context="战友的深情回忆，紧张、沉痛，饱含崇敬",
            sent_style=ss({8: "压低声音、紧张", 23: {"context": "惊恐、揪心", "rate": "+3%"}, 31: {"context": "痛苦、哽咽", "rate": "-10%"},
                           33: {"context": "崇敬、沉痛", "rate": "-10%"}, 35: "激昂、愤怒", 36: {"context": "激昂、深情"},
                           37: {"context": "沉痛、郑重，一字一顿", "rate": "-15%"}}))

L[10] = dict(voice=SN, rate="+0%", bgm="playful", context="少年回忆童年趣事，活泼、得意、带着调皮的幽默",
             sent_style=ss({15: "得意、神气", 17: "得意、神气", 19: "夸张、绘声绘色", 24: {"context": "模仿武打招式，响亮有力", "rate": "+5%"},
                            25: {"context": "模仿武打招式，响亮有力", "rate": "+5%"}, 26: {"context": "模仿武打招式，响亮有力", "rate": "+5%"},
                            27: {"context": "模仿锣鼓点，欢快", "rate": "+8%"}, 33: "紧张、懊丧", 38: {"context": "好奇、压低声音"},
                            41: {"context": "惊讶又觉得好笑", "rate": "-6%"}, 43: {"context": "释然、开心", "rate": "-6%"}}),
             tts_replace={"攒着观战": "窜着观战", "咋咋呼呼": "渣渣呼呼", "系上一根": "记上一根", "铁丝系一": "铁丝记一"})
L[11] = dict(voice=RY, rate="+0%", bgm="folk", context="科普讲解，清晰、沉稳，带着探索宇宙的好奇",
             sent_style=ss({0: {"context": "悠远、神往", "rate": "-6%"}, 7: "笃定", 9: "设问、引人思考", 19: "郑重", 22: "有趣、神秘",
                            32: "肯定", 37: "设问、引人思考", 41: {"context": "悠远、意味深长", "rate": "-10%"}}),
             tts_replace={"着陆": "酌陆"})
L[12] = dict(voice=RY, rate="+0%", bgm="poetic", context="介绍故宫，平稳从容、带着自豪和赞叹",
             sent_style=ss({1: {"context": "庄重", "rate": "-6%"}, 17: "赞叹", 19: "赞叹、雄浑", 52: "轻松、愉悦", 56: {"context": "由衷赞叹", "rate": "-8%"},
                            67: "惊叹", 70: {"context": "热情、亲切"}}),
             tts_replace={"攒在一起": "窜在一起", "重檐": "虫檐", "重重殿宇": "虫虫殿宇"})
L[13] = dict(voice=M191, rate="-2%", bgm="solemn", context="紧张又沉痛地讲述洪水中的故事，短句有力",
             roles={"老汉": {"voice": YB, "context": "沙哑、威严"}, "小伙子": {"voice": RY, "context": "年轻、倔强"}},
             quotes=[{"role": "老汉", "context": "沙哑地大声喊话、威严"}, {"role": "小伙子", "context": "人群里有人不满地喊"},
                     {"role": "老汉", "context": "冷冷地"}, {"role": "老汉", "context": "愤怒地吼"}, {"role": "小伙子", "context": "急切"},
                     {"role": "老汉", "context": "吼"}],
             sent_style=ss({1: {"context": "紧张有力", "rate": "+5%"}, 2: {"context": "紧张有力", "rate": "+5%"}, 11: {"context": "阴沉、紧张", "rate": "-6%"},
                            16: {"context": "庄重有力", "rate": "-10%"}, 33: "惊心", 35: {"context": "悲痛", "rate": "-8%"},
                            36: {"context": "空茫、沉痛", "rate": "-12%"}, 39: {"context": "沉痛、缓慢", "rate": "-12%"}, 40: {"context": "沉痛至极、一字一顿", "rate": "-15%"}}),
             tts_replace={"没腿深": "末腿深"})
_S = ["桑娜"] * 7 + ["渔夫", "桑娜", "渔夫", "桑娜", "渔夫", "桑娜", "桑娜", "渔夫", "渔夫", "桑娜", "桑娜", "渔夫", "桑娜", "渔夫", "渔夫", "渔夫", "桑娜"]
_SC = {0: "焦虑、祈祷", 5: "自言自语、怀着恐惧和决心", 6: "惊慌、自责", 8: "心虚、慌乱", 12: "强作镇定",
       13: "心虚、慌乱", 20: "犹豫、悲伤", 23: "轻轻地、带着释然"}
L[14] = dict(voice=M191, rate="-4%", bgm="solemn", context="沉稳、深情地讲述穷苦渔家的故事，风暴夜的紧张和人性的温暖",
             roles={"桑娜": {"voice": ZX, "context": "善良的渔家妇女，忐忑"}, "渔夫": {"voice": YB, "context": "粗犷、疲惫而善良的渔夫"}},
             quotes=[{"role": r, "context": _SC[i]} if i in _SC else r for i, r in enumerate(_S)],
             sent_style=ss({2: "温暖", 33: {"context": "压低、凝重", "rate": "-8%"}, 35: {"context": "沉痛", "rate": "-8%"},
                            37: {"context": "动情", "rate": "-10%"}, 40: "激动", 59: {"context": "沉默的停顿", "rate": "-8%"},
                            65: "严肃、忧虑", 71: {"context": "温柔、欣慰", "rate": "-10%"}}))
_G = [None, "我", "老班长", "我", "老班长", "我", "老班长", "我", "老班长", "老班长", "我", "老班长", "老班长", "我", "老班长", "老班长",
      "老班长", "老班长", "我", "老班长", "我", "老班长", "我"]
_GC = {2: "装作轻松", 4: "支支吾吾", 6: "轻声、恳切", 9: {"context": "低沉、动情", "rate": "-6%"}, 15: "严厉", 16: "笑着掩饰",
       17: "严厉", 18: "快活", 19: "焦急、祈求", 20: {"context": "虚弱、断断续续", "rate": "-10%"}, 21: "哭着喊", 22: {"context": "虚弱、断断续续", "rate": "-12%"}}
_GQ = []
for i, r in enumerate(_G):
    c = _GC.get(i)
    _GQ.append({"role": r, **(c if isinstance(c, dict) else {"context": c})} if c and r else r)
_GQ.append({"role": "我", "context": "撕心裂肺地哭喊"})
L[15] = dict(voice=M191, rate="-4%", bgm="solemn", context="深情回忆长征路上的老班长，沉痛、崇敬",
             roles={"老班长": {"voice": YB, "context": "朴实、慈祥的老炊事班长"}, "我": {"voice": RY, "context": "年轻的小战士，生病虚弱"}},
             quotes=_GQ,
             sent_style=ss({23: {"context": "震惊", "rate": "-8%"}, 40: {"context": "哽咽", "rate": "-8%"}, 48: {"context": "哽咽", "rate": "-8%"},
                            75: {"context": "沉痛", "rate": "-10%"}, 78: {"context": "沉痛至极", "rate": "-12%"},
                            82: {"context": "深情、崇敬、庄严", "rate": "-12%"}}),
             tts_replace={"数他岁数": "暑他岁数", "和着青稞": "货着青稞", "重重叠叠": "虫虫叠叠"})
L[16] = dict(voice=ZX, rate="+0%", bgm="folk", context="明快、生机勃勃，讲道理亲切自然",
             sent_style=ss({1: "轻快、跳跃", 12: "热烈", 16: "肯定", 20: {"context": "郑重、勉励", "rate": "-8%"}}),
             tts_replace={"长": "涨", "处暑": "楚暑"})
L[17] = dict(voice=VV, rate="+0%", bgm="playful", context="小女孩讲自己盼下雨的心事，天真、俏皮、急切",
             roles={"妈妈": {"voice": V("female_wenroumama"), "context": "温和，带着笑意"}, "我": {"voice": VV, "context": "小女孩，急切、找借口"}},
             quotes=[{"role": "妈妈", "context": "嗔怪"}, None, {"role": "我", "context": "兴奋地喊"}, "妈妈", {"role": "我", "context": "嘟囔"},
                     "妈妈", {"role": "我", "context": "讨好、央求"}, {"role": "妈妈", "context": "笑着"}, {"role": "我", "context": "找借口、心虚"},
                     {"role": "妈妈", "context": "疑惑"}, {"role": "我", "context": "心虚、越说越小声"}, {"role": "妈妈", "context": "意味深长地笑"},
                     {"role": "我", "context": "欢天喜地"}],
             sent_style=ss({19: "陶醉、向往", 22: "兴奋", 49: "惊奇", 54: "向往", 59: "惊喜、激动", 65: {"context": "欢快、俏皮", "rate": "+3%"}}),
             tts_replace={"长着两只": "涨着两只", "没长痱子": "没涨痱子", "还能长云": "还能涨云", "系好扣": "记好扣"})

L[18] = dict(voice=M191, rate="-10%", bgm="poetic", context="吟诵古诗，有韵律、有意境", recite={"style": "poem"},
             sent_style=ss({1: {"context": "雄浑、豪迈", "rate": "-8%"}, 2: {"context": "浪漫、神往"}, 5: {"context": "悠远、迷蒙", "rate": "-12%"},
                            8: {"context": "清新、喜悦", "rate": "-12%"}}),
             tts_replace={"茅檐长扫": "茅檐常扫"})
L[19] = dict(voice=RY, rate="+0%", bgm="folk", context="真诚、恳切地讲述保护地球的道理，带着忧思与呼吁",
             sent_style=ss({1: {"context": "温柔、赞美", "rate": "-6%"}, 4: "郑重", 11: "疑问", 13: "坚定",
                            17: {"context": "深情的感叹", "rate": "-8%"}, 19: {"context": "沉重、坚定", "rate": "-8%"},
                            21: "恳切、呼吁", 22: {"context": "深情呼吁", "rate": "-10%"}}),
             tts_replace={"数不清": "暑不清"})
L[20] = dict(voice=M191, rate="-4%", bgm="folk", context="深沉、敬佩地讲述种树老人的事迹",
             roles={"老人": {"voice": YB, "context": "八十一岁的山村老人，朴实"}},
             quotes=[None, "老人"],
             sent_style=ss({6: {"context": "古朴、引述"}, 7: "惊叹、敬佩", 14: {"context": "沉痛", "rate": "-8%"}, 19: "赞叹",
                            30: {"context": "心酸", "rate": "-8%"}, 33: {"context": "崇敬", "rate": "-8%"},
                            34: {"context": "领悟、深情、坚定", "rate": "-12%"}}),
             tts_replace={"县志载": "县志宰"})
L[21] = dict(voice=YB, rate="-2%", bgm="folk", context="朴实、欢快、充满泥土气息地朗诵，洋溢着翻身农民的喜悦",
             sent_style=ss({0: {"context": "深情、郑重", "rate": "-6%"}, 11: "俏皮、欢快", 13: "回忆、带点心酸", 15: "欢喜",
                            19: {"context": "甜美、满足", "rate": "-6%"}, 21: {"context": "欢快、余韵悠长", "rate": "-6%"}}),
             tts_replace={"又耙了": "又坝了", "耙得": "坝得", "耙过地": "坝过地", "边耙地": "边坝地", "完场": "完常", "长得": "涨得"})

L[22] = dict(voice=M191, rate="-8%", bgm="poetic", context="诵读文言文，古朴、有韵味、节奏分明", recite={"style": "prose"},
             roles={"锺子期": {"voice": YB, "context": "知音，由衷赞叹"}, "牧童": {"voice": V("male_tiancaitongsheng"), "context": "天真、直率"}},
             quotes=[{"role": "锺子期", "context": "赞叹、雄浑"}, {"role": "锺子期", "context": "赞叹、悠长"}, {"role": "牧童", "context": "笑着、理直气壮"}, None],
             sent_style=ss({4: {"context": "悲痛、决绝", "rate": "-14%"}, 9: "从容、带笑", 11: {"context": "郑重", "rate": "-10%"}}),
             tts_replace={"汤汤": "伤伤", "为鼓琴者": "位鼓琴者", "处士": "楚士", "好书画": "号书画", "曝书画": "铺书画"})
L[23] = dict(voice=ZX, rate="-4%", bgm="poetic", context="优美、抒情地讲述传说，充满对音乐的赞美",
             roles={"姑娘": {"voice": VV, "context": "十六七岁的盲姑娘，温柔"}, "哥哥": {"voice": RY, "context": "贫穷的皮鞋匠，朴实"},
                    "贝多芬": {"voice": M191, "context": "温和、真诚"}},
             quotes=[{"role": "姑娘", "context": "向往、惋惜"}, {"role": "哥哥", "context": "无奈"}, {"role": "姑娘", "context": "体贴地安慰"},
                     {"role": "哥哥", "context": "疑惑"}, {"role": "贝多芬", "context": "温和"}, {"role": "姑娘", "context": "激动、惊喜"},
                     {"role": "贝多芬", "context": "温柔"}],
             sent_style=ss({19: {"context": "轻柔、清幽", "rate": "-8%"}, 22: {"context": "舒缓、宁静", "rate": "-8%"},
                            25: {"context": "激昂", "rate": "+3%"}, 26: "汹涌、激昂", 28: {"context": "深情", "rate": "-8%"},
                            29: {"context": "陶醉", "rate": "-8%"}}))
L[24] = dict(voice=RY, rate="+0%", bgm="playful", context="轻松、风趣地讲解京剧的妙处，像在和观众聊天",
             sent_style=ss({4: "赞赏", 8: "风趣", 20: {"context": "先紧张后戛然一停", "rate": "-4%"}, 21: "好奇地发问",
                            28: "反问、俏皮", 29: "反问、俏皮", 30: "肯定、风趣", 31: "郑重"}),
             tts_replace={"绱鞋底": "上鞋底", "刀（枪）下场": "刀（枪）下厂"})
L[25] = dict(voice=M191, rate="-4%", bgm="folk", context="成年人回忆童年伙伴，温暖、怀念，带着淡淡的惆怅",
             roles={"闰土": {"voice": V("male_tiancaitongsheng"), "context": "海边乡下少年，见多识广、兴致勃勃"},
                    "我": {"voice": SN, "context": "城里少爷，好奇"}},
             quotes=["闰土", "闰土", {"role": "我", "context": "好奇"}, {"role": "闰土", "context": "神秘、兴奋"}, {"role": "我", "context": "有点害怕"},
                     {"role": "闰土", "context": "得意"}, "闰土"],
             sent_style=ss({0: {"context": "如画、悠远", "rate": "-8%"}, 33: {"context": "感叹", "rate": "-10%"}, 35: "感慨",
                            36: {"context": "难过", "rate": "-6%"}, 37: {"context": "怀念、惆怅", "rate": "-10%"}}),
             tts_replace={"装弶": "装酱"})
L[26] = dict(voice=M191, rate="-6%", bgm="poetic", context="如梦如幻、低回优美地吟述，昏沉夜里的美丽梦境",
             sent_style=ss({5: {"context": "轻柔、神往", "rate": "-8%"}, 6: "赞美", 24: "明朗、欣喜", 27: "骤然一惊",
                            29: "急切、珍爱", 31: {"context": "怅惘、余韵悠长", "rate": "-12%"}}),
             tts_replace={"参差": "岑疵", "伽蓝": "茄蓝", "泼刺": "泼辣"})
L[27] = dict(voice=ZX, rate="-4%", bgm="solemn", context="深情回忆伯父，亲切、怀念、敬仰",
             roles={"伯父": {"voice": YB, "context": "慈祥、幽默"}, "我": {"voice": V("female_mengyatou"), "context": "天真的小女孩"},
                    "爸爸": {"voice": M191, "context": "关切"}, "拉车的": {"voice": RY, "context": "痛苦、虚弱"},
                    "阿三": {"voice": V("female_popo"), "context": "朴实、感激"}},
             quotes=[{"role": "伯父", "context": "笑着、意味深长"}, "我", {"role": "伯父", "context": "微笑着"}, "我", {"role": "伯父", "context": "笑着"},
                     "伯父", "我", {"role": "伯父", "context": "意味深长"}, {"role": "我", "context": "不解"}, "我",
                     {"role": "伯父", "context": "意味深长"}, {"role": "我", "context": "恍然"}, {"role": "我", "context": "天真"},
                     "爸爸", {"role": "拉车的", "context": "痛苦、低微"}, {"role": "拉车的", "context": "痛苦、低微"},
                     {"role": "拉车的", "context": "感激"}, {"role": "阿三", "context": "感念、心疼"}],
             sent_style=ss({4: "惊异", 33: "欢快", 46: {"context": "温暖、赞美", "rate": "-6%"}, 63: "同情、不解",
                            67: {"context": "凝重", "rate": "-8%"}, 68: {"context": "沉重", "rate": "-10%"},
                            73: {"context": "崇敬、深情", "rate": "-12%"}}),
             tts_replace={"数不清": "暑不清", "扎好": "匝好"})
L[28] = dict(voice=M191, rate="-6%", bgm="solemn", context="饱含爱憎、铿锵有力地朗诵纪念鲁迅的诗",
             sent_style=ss({0: {"context": "深沉、发人深省", "rate": "-10%"}, 1: {"context": "深沉、坚定", "rate": "-10%"},
                            2: "讽刺、轻蔑", 8: "有力、痛快", 9: {"context": "深情、坚定"}, 11: {"context": "深情、充满希望", "rate": "-8%"},
                            13: {"context": "崇敬、高昂，最后的“很高”放慢", "rate": "-10%"}}))

TARGET = -12  # 用户定：整册旁白 -12%（2026-11-24）。各句/角色/台词的 rate 随旁白同幅平移，保留相对快慢
def _pct(r): return int(str(r).rstrip("%"))
def shift_rates(cfg, target):
    delta = target - _pct(cfg.get("rate", "+0%"))
    f = lambda r: "%+d%%" % max(-25, min(0, _pct(r) + delta))
    cfg["rate"] = "%+d%%" % target
    for v in (cfg.get("sent_style") or {}).values():
        if "rate" in v: v["rate"] = f(v["rate"])
    for v in (cfg.get("roles") or {}).values():
        if "rate" in v: v["rate"] = f(v["rate"])
    for v in cfg.get("quotes") or []:
        if isinstance(v, dict) and "rate" in v: v["rate"] = f(v["rate"])

def make(n):
    d = glob.glob(f"{ROOT}/{n:02d}-*/")[0]
    cfg = {"subject": "语文", "edition": "统编版", "volume": "六年级上册", "lesson_no": n, "unit": U[str(n)],
           "voice": M191, "rate": "-4%", "pitch": "+0Hz", "read_title": True, "read_author": False, "subtitle_max_chars": 12,
           "timing": {"intro": 2.0, "after_title": 2.0, "gap_sentence": 1.0, "gap_paragraph": 1.6, "outro": 6.5, "extra_pause_before": {}},
           "shots_note": "写实 AI 版镜头写在 shots.json。", "bgm": "folk", "sfx": []}
    cfg.update(L[n])
    shift_rates(cfg, TARGET)
    if "quotes" in cfg:
        q = open(d + "text.txt").read().split("\n", 2)[2].count("“")
        assert q == len(cfg["quotes"]), (n, q, len(cfg["quotes"]))
    json.dump(cfg, open(d + "script.json", "w"), ensure_ascii=False, indent=2)
    print("ok", n, os.path.basename(d[:-1]))
for n in (map(int, sys.argv[1:]) if sys.argv[1:] else sorted(L)): make(n)
