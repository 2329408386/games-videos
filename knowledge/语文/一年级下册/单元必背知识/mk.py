"""一下语文 单元必背知识（PDF 每单元一页）→ 每单元两集 3D 对话：A 字音字形、B 词语句子。卡片内容逐条校验 source.md。"""
import json, re, sys, os
B = os.path.dirname(os.path.abspath(__file__)) + "/"
SRC = open(B + "source.md", encoding="utf-8").read()
SRCN = re.sub(r"\s+", "", SRC)
EPS = {}
CN = "一二三四五六七八"


def chk(s):
    s = re.sub(r"\s+", "", s)
    for tok in re.split(r"[·/]", s):
        if tok and tok not in SRCN:
            raise SystemExit(f"卡片内容不在 source.md：{tok}")


def S(id, scene, action, lines, card=None, **kw):
    d = {"id": id, "scene": scene, "action": action, "lines": [[l[0], l[1]] for l in lines]}
    say = {str(i): l[2] for i, l in enumerate(lines) if len(l) > 2}
    if say: d["say"] = say
    if card:
        free = card.pop("free", False)
        if not free:
            if card.get("big"): chk(card["big"])
            for t, x in card.get("rows", []): chk(x)
        d["card"] = card
    d.update(kw)
    return d


def R(*rows): return [["", r] for r in rows]


NT = "no readable text or letters anywhere"
INL = ", in an inland Chinese town far from the sea, no sea, no beach, no palm trees, " + NT
CLASS = "A bright cheerful classroom of plush animal pupils with small wooden desks and a green chalkboard with only colorful doodles, " + NT
DESK = "A bright cozy children's study corner with a wooden desk, a lamp, crayons and an open notebook with only blank scribble lines, inside a cozy bedroom, indoors, no sea, no beach, no palm trees, " + NT
LIB = "A cozy little library corner with low bookshelves of colorful books with blank covers and a soft round rug, " + NT
PARK = "A green park on a clear sunny day with a small hill, a stream and flowers" + INL
PLAY = "A sunny school playground with a red running track, green grass and a tall flagpole with a red flag" + INL
GARDEN = "A spring flower garden full of colorful flowers and fluttering butterflies" + INL
POND = "A peaceful lotus pond in summer with big round green lotus leaves, pink lotus flowers and little fish in clear water" + INL
HOME = "A warm cozy family living room with a sofa, a round dining table and a window, every character is a plush cartoon animal, no humans, indoors, " + NT
INDOOR = ("cozy", "classroom", "room", "stage", "library", "study corner", "indoors")
WRITE = ", the bunny writes in the air with her paw like a brush"


SAYFIX = {"朝对夕": "招对夕", "朝霞不出门": "招霞不出门"}  # 朝 zhāo 模型常读成 cháo


def save(n, u, title, shots):
    for s in shots:
        for i, (w, t) in enumerate(s["lines"]):
            src = s.get("say", {}).get(str(i), t)
            for a, b in SAYFIX.items(): src = src.replace(a, b)
            if src != t: s.setdefault("say", {})[str(i)] = src
    for s in shots:  # 定妆图是海滩，户外场景不写内陆约束就漂到海边椰林
        if "no palm" not in s["scene"] and "beach" not in s["scene"] and not any(k in s["scene"] for k in INDOOR):
            s["scene"] = s["scene"].rstrip(", ") + INL
    CAM = ["medium shot", "close-up shot from a slightly low angle", "wide shot showing more of the room", "medium shot from the side"]
    for i, s in enumerate(shots):  # 同一场景提示词会出同一张首帧，换机位避免相邻镜头雷同
        s["scene"] = s["scene"] + ", " + CAM[i % 4]
    for i, s in enumerate(shots):
        c = sum(len(l[1]) for l in s["lines"])
        if c > 43: print("LONG", n, s["id"], c, file=sys.stderr)
        if s["id"] in ("01_title", "99_bye"): continue
        s["id"] = f"{i + 1:02d}_{s['id']}"
    d = {"lesson_title": "单元必背知识", "volume": "一下语文", "title_tag": f"一下语文 · 第{CN[u - 1]}单元",
         "ep": n, "ep_title": title, "bgm": "playful", "bgm_volume": 0.16, "shots": shots}
    json.dump(d, open(B + f"ep{n}_3d.json", "w"), ensure_ascii=False, indent=2)
    EPS[n] = (title, len(shots))


def bye(scene, a, b):
    return S("99_bye", scene, "The two friends wave goodbye to the camera with big smiles.", [["柚", a], ["墨", b]])


def unit(u):
    return SRC.split(f"## 第{CN[u - 1]}单元")[1].split("\n## ")[0]


def sec(u, name):
    m = re.search(r"### (?:[一二三四五六七八九十]+、)?" + name + r"\n(.*?)(?=\n###|\Z)", unit(u), re.S)
    return m.group(1).strip() if m else None


def split_even(lst, k):
    g = -(-len(lst) // k)
    n = -(-len(lst) // g) if g else 0
    out, i = [], 0
    for j in range(g):
        m = len(lst[i:]) // (g - j) + (1 if len(lst[i:]) % (g - j) else 0)
        out.append(lst[i:i + m]); i += m
    return out


# ---------------- 单元专属数据 ----------------
U = {
 1: dict(
    titleA=(PARK + ", spring blossoms on one side and a few falling autumn leaves on the other, the penguin holds a leaf and a flower",
            "The penguin looks from the flower to the leaf, puzzled; the bunny laughs and waves.",
            [["墨", "第一单元的字，我总是读错写错！"], ["柚", "那我们把易错的字音字形，一个一个过一遍！"]]),
    titleB=(PARK + ", a warm spring breeze, the bunny holds a small kite, the penguin reads a small book",
            "A breeze lifts the kite; the penguin looks up from the book and smiles.",
            [["柚", "第一单元的词语和古诗，我们来背一背！"], ["墨", "春风吹，我也背得快！"]]),
    zy_tips=[["墨", "霜和池，都是翘舌音！"], ["墨", "让开的让，读四声！"], ["墨", "合唱的唱，也是翘舌音！"]],
    tongyin=["冬天，东西，冬雪，山东，读音都一样！", "青山，清水，青草，清明，读音也一样！"],
    sent=[],
    poem=(("春晓", "唐", "孟浩然"),
          ["A quiet countryside house at dawn in spring, birds chirping on blossoming branches outside the window, the penguin stretches sleepily in bed, indoors view through the window",
           "A spring garden after a night of wind and rain, wet fallen pink petals on the ground, the bunny and the penguin look at the petals"],
          [["墨", "春天睡得香，天亮了都不知道！"], ["柚", "一夜风雨，不知道落了多少花呀。"]]),
    byeA=("字音字形，读准写对！", "我再也不把人写成入啦！"), byeB=("词语和古诗，天天读一读！", "春眠不觉晓，我要早起！")),
 2: dict(
    titleA=(PLAY + ", the bunny and the penguin stand by the flagpole",
            "The red flag waves in the wind; the penguin salutes proudly; the bunny smiles.",
            [["墨", "第二单元，我最喜欢升旗那一课！"], ["柚", "我们先把易错的字音字形学一学！"]]),
    titleB=(PLAY + ", the bunny holds an open book, the penguin looks up at the waving flag",
            "The flag flutters; the penguin points at it; the bunny opens the book.",
            [["柚", "第二单元的词语和句子，我们来背一背！"], ["墨", "还有一首古诗，我也要背！"]]),
    zy_tips=[["墨", "幸福的幸，是后鼻音！"], ["墨", "诉说的诉，是平舌音！"], ["墨", "填一填的填，是前鼻音！"]],
    tongyin=None,
    sent=[(GARDEN + ", flowers opening in the sunshine, the bunny and penguin watch butterflies",
           [["柚", "花儿在阳光下开放。"], ["墨", "仿写：蝴蝶在花丛中飞舞。"]],
           {"rows": [["例句", "花儿在阳光下开放。"], ["仿写", "蝴蝶在花丛中飞舞。"]]}),
          ("A wide beach at sunrise with a golden sun rising over the sea, the penguin stands on the sand dreaming with his flippers clasped",
           [["墨", "我多想去北京看看！"], ["柚", "仿写：我多想去海边看看日出！"]],
           {"rows": [["例句", "我多想去北京看看！"], ["仿写", "我多想去海边看看日出！"]]}),
          (HOME + ", a dinner table full of tasty home-cooked dishes, the penguin eats happily",
           [["柚", "广场上的升旗仪式非常壮观。"], ["墨", "仿写：妈妈做的饭菜非常好吃。"]],
           {"rows": [["例句", "广场上的升旗仪式非常壮观。"], ["仿写", "妈妈做的饭菜非常好吃。"]]})],
    poem=(("寻隐者不遇", "唐", "贾岛"),
          ["A tall old pine tree on a misty mountain slope, a little plush bear cub with a herb basket, no humans points up the mountain, the penguin asks him",
           "High green mountains wrapped in thick white clouds and mist, the bunny and penguin look up searching"],
          [["墨", "师父去采药啦！"], ["柚", "就在山里，可云太深，找不到。"]]),
    byeA=("易错字音字形，多读多写！", "北字的笔顺，我记牢啦！"), byeB=("词语、句子、古诗，都背熟啦！", "我多想去北京看看！")),
 3: dict(
    titleA=(PLAY + ", little plush animals jump rope, the penguin holds a jump rope",
            "The penguin jumps rope clumsily and trips; the bunny laughs and helps him up.",
            [["墨", "第三单元，有好多多音字，我分不清！"], ["柚", "别急，我们一个一个来分清楚！"]]),
    titleB=(PLAY + ", the bunny holds a ball, the penguin holds a storybook",
            "The penguin waves the storybook; the bunny bounces the ball.",
            [["柚", "第三单元的词语、句子和古诗，一起背！"], ["墨", "跳绳、讲故事，我都会搭配！"]]),
    zy_tips=[["墨", "种树的种，读四声！"], ["墨", "邻居的邻是前鼻音，跳绳的绳是后鼻音！"]],
    zy_say={0: {0: "忽然，喊叫，众树。"}},
    tongyin=["江河，和好，合唱，禾苗，读音都一样！", "自己，写字，自从，生字，读音也一样！"],
    sent=[("A small pond in a farmyard, a little duckling swims fast across the water towards a little rooster standing on the bank, the bunny and penguin watch",
           [["柚", "小鸭子飞快地游到小公鸡身边。"], ["墨", "飞快地游，游得真快！"]],
           {"rows": R("小鸭子飞快地游到小公鸡身边。")}),
          ("A big green tree with many magpies building nests and singing on its branches, the bunny and penguin smile under it",
           [["柚", "树很快乐，喜鹊也很快乐。"], ["墨", "有了好朋友，大家都快乐！"]],
           {"rows": R("树很快乐，喜鹊也很快乐。")})],
    poem=(("赠汪伦", "唐", "李白"),
          ["A small wooden boat by a riverbank ready to leave, plush animal friends on the shore stamping feet, no humans and singing goodbye, the bunny and penguin in the boat",
           "A deep clear green lake surrounded by blooming pink peach trees, the boat drifting away, friends waving from the shore"],
          [["墨", "岸上有人踏着节拍唱歌送他！"], ["柚", "潭水再深，也比不上朋友的情谊。"]]),
    byeA=("多音字，要看词语来读！", "音乐的乐，快乐的乐，分清啦！"), byeB=("词语句子，读熟用好！", "桃花潭水深千尺！")),
 4: dict(
    titleA=(HOME + ", a plate of rice dumplings wrapped in green leaves on the table, the penguin sniffs them",
            "The penguin sniffs the dumplings happily; the bunny gently moves the plate away and opens a book.",
            [["墨", "第四单元，我最爱吃粽子！"], ["柚", "先把易错的字音字形学会，再吃粽子！"]]),
    titleB=(HOME + ", a big family of plush bunnies and penguins gathered around a dinner table",
            "The family laughs together; the bunny and the penguin turn to the camera.",
            [["柚", "第四单元的词语、句子和成语，一起背！"], ["墨", "一家人欢聚一堂！"]]),
    zy_tips=[["墨", "安静的静，是后鼻音！"], ["墨", "粽子的粽，是平舌音！"]],
    tongyin=["再见，正在，再会，在家，读音都一样！", "支出，船只，一支笔，读音也一样！"],
    sent=[("A cozy bedroom window, outside little plush friends play in the sunny yard, the penguin presses his face to the window excitedly, indoors",
           [["柚", "我一看窗外心就乱跳。"], ["墨", "仿写：雨一停我们就出发。"]],
           {"rows": [["例句", "我一看窗外心就乱跳。"], ["仿写", "雨一停我们就出发。"]]}),
          (HOME + ", an old plush bunny with long rabbit ears, white fur and round glasses hands out rice dumplings wrapped in green leaves to the bunny and the penguin, all plush cartoon animals",
           [["柚", "外婆包的粽子十分好吃。"], ["墨", "仿写：今天的天气十分晴朗。"]],
           {"rows": [["例句", "外婆包的粽子十分好吃。"], ["仿写", "今天的天气十分晴朗。"]]})],
    words=[(HOME + ", a big family of plush rabbits with long ears (old rabbits with white fur, adult rabbits and little bunnies) gathered warmly, a little bunny helps an old rabbit sit down, all plush cartoon animals",
            [["柚", "尊老爱幼，其乐融融，血浓于水，手足情深。"], ["墨", "一家人，真亲！"]], "尊老爱幼 · 其乐融融|血浓于水 · 手足情深"),
           (HOME + ", the whole plush rabbit family with long ears cooks dinner together and then sits at a round table smiling",
            [["柚", "同心协力，同甘共苦，天伦之乐，欢聚一堂。"], ["墨", "过年我们就欢聚一堂！"]], "同心协力 · 同甘共苦|天伦之乐 · 欢聚一堂")],
    byeA=("易错字音字形，记牢啦！", "再字的第四笔是竖！"), byeB=("成语读一读，越读越香！", "比粽子还香！")),
 5: dict(
    titleA=(PARK + ", dragonflies and butterflies fly over the grass, the penguin chases a butterfly",
            "The penguin chases a butterfly and spins around; the bunny laughs and calls him back.",
            [["墨", "第五单元，有好多小虫子！"], ["柚", "我们先学易错的字音字形！"]]),
    titleB=(PARK + ", the bunny and penguin sit on the grass in a warm breeze",
            "A soft breeze moves the grass; birds sing; the two turn to the camera.",
            [["柚", "第五单元的词语和歇后语，一起背！"], ["墨", "歇后语？我最爱猜！"]]),
    zy_tips=[["墨", "捉迷藏的藏，读二声！"], ["墨", "操场的操，是平舌音！"], ["墨", "专门的专，是翘舌音！"]],
    tongyin=["今天，公斤，今后，斤两，读音都一样！", "夕阳，西方，除夕，江西，读音也一样！", "语言，风雨，鸟语，雨衣，读音也一样！"],
    sent=[],
    xie=[("A field of tall sesame plants with flowers blooming up the stalk level by level",
          [["柚", "芝麻开花——"], ["墨", "节节高！一节比一节高！"]], "芝麻开花——节节高"),
         ("A bamboo basket dipped into a well, water pouring out through its gaps, the penguin looks surprised",
          [["柚", "竹篮打水——"], ["墨", "一场空！水全漏光啦！"]], "竹篮打水——一场空"),
         ("An old village well with many wooden buckets going up and down on ropes, the penguin looks nervous",
          [["柚", "十五个吊桶打水——"], ["墨", "七上八下！心里好紧张！"]], "十五个吊桶打水——七上八下")],
    byeA=("易错字音字形，一个不落！", "运字第六笔，横折折撇！"), byeB=("歇后语，前后连起来记！", "芝麻开花，节节高！")),
 6: dict(
    titleA=("A sunny beach with gentle white waves rolling in, seashells on the sand, the bunny and penguin play with the waves",
            "A little wave splashes the penguin's feet; he jumps back laughing; the bunny laughs too.",
            [["墨", "第六单元，浪花好淘气！"], ["柚", "我们先学易错的字音字形！"]]),
    titleB=(POND + ", the bunny and penguin sit on the bank",
            "A frog jumps onto a lotus leaf; the two turn to the camera with smiles.",
            [["柚", "第六单元的词语、句子和谚语，一起背！"], ["墨", "我还会看天气呢！"]]),
    zy_tips=[["墨", "露珠的露，读四声！"], ["墨", "翅膀的翅，是翘舌音！"], ["墨", "闷热的闷，读一声；蒲扇的扇，读四声！", "焖热的焖，读一声；蒲善的善，读四声！"]],
    zy_say={2: {0: "焖热，蒲善，牵手。"}},
    tongyin=["首先，双手，一首诗，读音都一样！", "尖角，中间，刀尖，时间，读音也一样！"],
    sent=[("A sunny beach with playful white waves splashing onto the sand, the bunny and penguin laugh",
           [["柚", "浪花就像淘气的小娃娃。"], ["墨", "浪花唱着笑着跑来了。"]],
           {"rows": R("浪花就像淘气的小娃娃。", "浪花唱着笑着跑来了。")}),
          (POND + ", a little white plush rabbit bends over cutting grass on a green hillside nearby",
           [["柚", "荷叶圆圆的，绿绿的。"], ["墨", "小白兔弯着腰在山坡上割草。"]],
           {"rows": R("荷叶圆圆的，绿绿的。", "小白兔弯着腰在山坡上割草。")})],
    words=[("Rosy red clouds glowing in the morning sky over a quiet village, then a mountain with clouds around its top",
            [["柚", "朝霞不出门，晚霞行千里。"], ["墨", "有雨山戴帽，无雨半山腰。"]], "朝霞不出门，晚霞行千里。|有雨山戴帽，无雨半山腰。"),
           ("A line of ants carrying food across a path under a dark cloudy sky before rain",
            [["柚", "早晨下雨当日晴，晚上下雨到天明。"], ["墨", "蚂蚁搬家蛇过道，大雨不久要来到。"]], "早晨下雨当日晴，|晚上下雨到天明。|蚂蚁搬家蛇过道，|大雨不久要来到。")],
    byeA=("易错字音字形，读准写好！", "朵字的横折弯，没有钩！"), byeB=("谚语读一读，会看天气啦！", "蚂蚁搬家，我就带伞！")),
 7: dict(
    titleA=(CLASS + ", the penguin runs in late with his schoolbag, the bunny sits at her desk",
            "The penguin rushes in breathless; the bunny points to the clock on the wall and smiles.",
            [["墨", "第七单元，我又迟到啦！"], ["柚", "先把易错的字音字形学好吧！"]]),
    titleB=(LIB + ", the bunny reads a thick book, the penguin carries a stack of books",
            "The penguin wobbles with the stack of books; the bunny steadies them and laughs.",
            [["柚", "第七单元的词语、句子和名言，一起背！"], ["墨", "我要读好多好多书！"]]),
    zy_tips=[["墨", "迟到的迟，是翘舌音！"], ["墨", "扔掉的扔，读一声！"], ["墨", "洗澡的澡，是平舌音！"]],
    tongyin=["知识，支出，船只，知道，读音都一样！", "来往，上网，往后，结网，读音也一样！",
             "远近，进出，相近，进入，读音都一样！", "毛巾，今天，公斤，头巾，读音也一样！"],
    sent=[("A street crossing in a small town with a traffic light just turning red, the penguin runs up out of breath, light rain starting, the bunny holds an umbrella",
           [["柚", "要是早一分钟，就能赶上绿灯了。"], ["墨", "仿写：要是带伞，就不会淋雨了。"]],
           {"rows": [["例句", "要是早一分钟，|就能赶上绿灯了。"], ["仿写", "要是带伞，|就不会淋雨了。"]]})],
    words=[(LIB + ", the bunny raises her paw to ask a question, the penguin listens",
            [["柚", "不知则问，不能则学。"], ["墨", "不懂就问，不会就学！"]], "不知则问，不能则学。——《荀子》"),
           ("A long winding road through mountains and fields, the bunny and penguin walk with backpacks and books",
            [["柚", "一日无书，百事荒芜。"], ["墨", "读万卷书，行万里路。"]], "一日无书，百事荒芜。——陈寿|读万卷书，行万里路。——董其昌")],
    byeA=("易错字音字形，多练几遍！", "坐字里，是两个点！"), byeB=("名言记心里，天天读书！", "读万卷书，行万里路！")),
 8: dict(
    titleA=("A sunny grassland with a big friendly elephant and a little monkey" + INL + ", the bunny and penguin wave",
            "The elephant swings its trunk; the penguin waves back excitedly; the bunny laughs.",
            [["墨", "第八单元，有大象，还有小猴子！"], ["柚", "我们先学易错的字音字形！"]]),
    titleB=("A farmyard at dawn with a white rooster with a bright red comb standing proudly",
            "The rooster flaps its wings; the penguin covers his ears; the bunny laughs.",
            [["柚", "最后一个单元的词语、句子和古诗！"], ["墨", "背完一下就全学会啦！"]]),
    zy_tips=[["墨", "新娘的娘，是后鼻音！"], ["墨", "成熟的熟，读二声！"], ["墨", "吵闹的吵，是翘舌音！"]],
    tongyin=["不久，九月，长久，九天，读音都一样！", "到头，知道，到来，道路，读音也一样！"],
    sent=[("A green forest, a little monkey runs along a path shouting loudly with his mouth open, the bunny and penguin watch",
           [["柚", "小猴子一边跑一边大叫。"], ["墨", "仿写：我一边看电视，一边吃西瓜。"]],
           {"rows": [["例句", "小猴子一边跑一边大叫。"], ["仿写", "我一边看电视，|一边吃西瓜。"]]})],
    poem=(("画鸡", "明", "唐寅"),
          ["A proud white rooster with a bright red comb walking slowly across a farmyard",
           "Dawn over a quiet village, the white rooster crows loudly on a fence and all the doors of the houses open"],
          [["墨", "大公鸡，红冠子，白羽毛！"], ["柚", "它一叫，家家户户都开门了。"]]),
    byeA=("一下的字音字形，全部学完啦！", "我火眼金睛，一个也不错！"), byeB=("一下必背知识，全部背完啦！", "一叫千门万户开！")),
}

# 多音字台词
DY = {
 3: [(["只", "乐"], [["柚", "只有的只读三声，一只鸟的只读一声。"], ["墨", "音乐的乐，快乐的乐，也不一样！"]]),
     (["得"], [["墨", "非得的得，跑得快的得，读音不一样！"], ["柚", "对！非得读三声，跑得快读轻声。"]])],
 4: [(["了"], [["柚", "了解的了读三声，下雨了的了读轻声。", "瞭解的瞭读三声，下雨了的了读轻声。"], ["墨", "下雨了，我要带伞！"]])],
 6: [(["空"], [["柚", "空地的空读四声，天空的空读一声。", "控地的控读四声，天空的空读一声。"], ["墨", "气球飞上天空啦！"]])],
 7: [(["背", "呀"], [["柚", "背包的背读一声，后背的背读四声。"], ["墨", "哎呀的呀读一声，是呀的呀读轻声！"]]),
     (["结"], [["柚", "结果实的结读一声，结网的结读二声。", "接果实的接读一声，结网的结读二声。"], ["墨", "苹果树结果实，蜘蛛结网！", "苹果树接果实，蜘蛛结网！"]])],
 8: [(["哪"], [["墨", "天哪！哪里来的大象？"], ["柚", "天哪的哪读轻声，哪里的哪读三声。"]])],
}
TIP_SC = {"飞": "a little bird flying", "花": "a red flower", "北": "a compass", "方": "a square box", "光": "sunlight",
          "后": "a line of children", "告": "a notice board without words", "阳": "the sun", "走": "a path", "己": "a mirror",
          "再": "a waving paw", "衣": "a little jacket", "义": "", "运": "a ball", "跑": "running shoes", "物": "a toy cow",
          "采": "a flower basket", "尖": "a sharp pencil", "朵": "a flower", "车": "a toy car", "坐": "two plush friends sitting",
          "站": "a bus stop", "课": "a school book", "为": "", "身": "", "象": "a toy elephant"}


def epA(u):
    D = U[u]; n = 2 * u - 1
    sc, act, ln = D["titleA"]
    sh = [S("01_title", sc, act, ln, title=True)]
    # 易错字音
    zy = re.findall(r"(\S+?)（([a-zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜü]+)）", sec(u, "易错字音"))
    gs = split_even(zy, 4)
    assert len(gs) == len(D["zy_tips"]), (u, len(gs))
    for gi, g in enumerate(gs):
        for w, p in g: chk(f"{w}（{p}）")
        a = ["柚", "，".join(w for w, _ in g) + "。"]
        s2 = D.get("zy_say", {}).get(gi, {}).get(0)
        if s2: a.append(s2)
        sh.append(S("zy", CLASS + ", the bunny points at the chalkboard with a stick, the penguin reads after her",
                    "The bunny reads each word clearly; the penguin repeats with big mouth shapes, then raises a flipper to add a tip.",
                    [a, D["zy_tips"][gi]], card={"head": "易错字音", "rows": [[p, w] for w, p in g], "free": True}))
    # 多音字
    if sec(u, "多音字"):
        dy = {l.split("：")[0]: re.findall(r"(\S+?)（(.+?)）", l.split("：")[1]) for l in sec(u, "多音字").splitlines()}
        for zs, ln in DY[u]:
            rows = []
            for z in zs:
                for p, w in dy[z]: chk(f"{p}（{w}）"); rows.append([p, f"{z}（{w}）"])
            sh.append(S("dy", LIB + ", the bunny holds up a blank wooden card, the penguin scratches his head",
                        "The penguin looks puzzled; the bunny explains with a smile and the penguin nods.",
                        ln, card={"head": "多音字", "rows": rows, "free": True}))
    # 易错生字
    sz = [l.split("：", 1) for l in sec(u, "易错生字").splitlines()]
    i = 0
    while i < len(sz):
        g = [sz[i]]
        if i + 1 < len(sz) and len(sz[i][1]) + len(sz[i + 1][1]) <= 28: g.append(sz[i + 1])
        for z, b in g: chk(f"{z}：{b}")
        txt = "".join(f"{z}：{b}" + ("" if b.endswith("。") else "。") for z, b in g)
        sh.append(S("sz", DESK + WRITE + ", the penguin copies her on squared practice paper",
                    "The bunny traces each stroke slowly in the air with her paw; the penguin copies her stroke by stroke.",
                    [["柚", txt]], card={"head": "易错生字", "rows": [[z, b] for z, b in g]}))
        i += len(g)
    # 重点笔画 + 偏旁
    pp = []
    if sec(u, "重点笔画"): pp += [l.split("：") for l in sec(u, "重点笔画").split()]
    pp += [x.split("：") for x in sec(u, "重点偏旁").split()]
    for a, b in pp: chk(f"{a}：{b}")
    for g in split_even(pp, 4):
        txt = "。".join(f"{a}，{b}" for a, b in g) + "。"
        sh.append(S("pp", CLASS + ", the bunny holds a blank square wooden card and covers half of it with her paw",
                    "The bunny points at one half of the card and reads; the penguin reads the example characters after her.",
                    [["柚", txt]], card={"head": "笔画和偏旁" if any("横" in a for a, _ in g) else "重点偏旁",
                                         "rows": [[a, b] for a, b in g], "free": True}))
    # 形近字
    xj = re.findall(r"(\S)（(\S+?)）", sec(u, "形近字"))
    for a, b in xj: chk(f"{a}（{b}）")
    prs = [xj[i:i + 2] for i in range(0, len(xj), 2)]
    for g in split_even(prs, 3):
        rows = [[c, w] for pr in g for c, w in pr]
        sh.append(S("xj", DESK + ", the penguin holds two blank wooden cards side by side and squints at them",
                    "The penguin looks from one card to the other with a confused face; the bunny points out the difference and he nods.",
                    [["柚", "，".join(f"{pr[0][0]}和{pr[1][0]}" for pr in g) + "，长得像！"], ["墨", "看清楚，组词就不会错！"]],
                    card={"head": "形近字", "rows": rows, "free": True}))
    # 同音字
    ty = sec(u, "同音字")
    if ty:
        tl = [l.split("：") for l in ty.splitlines()]
        for (p, ws), say in zip(tl, D["tongyin"]): chk(f"{p}：{ws}")
        for gi in range(0, len(tl), 2):
            g = tl[gi:gi + 2]; ss = D["tongyin"][gi:gi + 2]
            lines = [["柚", ss[0]]] + ([["墨", ss[1]]] if len(ss) > 1 else [])
            sh.append(S("ty", LIB + ", the bunny and penguin read from an open book with blank pages together",
                        "The two read together rhythmically, nodding on each word, then give each other a high five.",
                        lines, card={"head": "同音字", "rows": [[p, " · ".join(ws.split())] for p, ws in g]}))
    sh.append(bye(CLASS, *D["byeA"]))
    save(n, u, f"第{CN[u - 1]}单元 字音字形", sh)


def epB(u):
    D = U[u]; n = 2 * u
    sc, act, ln = D["titleB"]
    sh = [S("01_title", sc, act, ln, title=True)]
    # 重点词语
    ws = sec(u, "重点词语").split()
    for g in split_even(ws, 10):
        h = (len(g) + 1) // 2
        rows = [" · ".join(g[i:i + 5]) for i in range(0, len(g), 5)]
        sh.append(S("cy", CLASS + ", the bunny and penguin take turns reading from a big open picture book",
                    "The bunny reads the first half; the penguin reads the second half proudly; they nod to each other.",
                    [["柚", "，".join(g[:h]) + "。"], ["墨", "，".join(g[h:]) + "。"]],
                    card={"head": "重点词语", "rows": R(*rows)}))
    # 反义词
    fy = sec(u, "反义词")
    if fy:
        fs = fy.split()
        for g in split_even(fs, 6):
            rows = [" · ".join(g[i:i + 3]) for i in range(0, len(g), 3)]
            txt = "，".join(x.replace("⇔", "对") for x in g) + "。"
            sh.append(S("fy", PARK + ", the bunny and penguin stand facing each other and act out opposites with their bodies",
                        "The bunny does one action and the penguin does the opposite one; they both laugh.",
                        [["柚", txt], ["墨", "意思相反，就是反义词！"]], card={"head": "反义词", "rows": R(*rows)}))
    # 词语搭配
    dp = sec(u, "词语搭配").split()
    for g in split_even(dp, 6):
        per = 2 if max(len(x) for x in g) > 6 else 3
        rows = [" · ".join(g[i:i + per]) for i in range(0, len(g), per)]
        txt = "，".join(x.replace("（", "").replace("）", "") for x in g) + "。"
        a, b = (txt, None) if len(txt) > 30 else (txt, "搭配得真好！")
        lines = [["柚", a]] + ([["墨", b]] if b else [])
        sh.append(S("dp", PARK + ", the bunny shows small blank wooden cards and the penguin matches them together on the grass",
                    "The penguin puts two cards together; the bunny claps and nods.",
                    lines, card={"head": "词语搭配", "rows": R(*rows)}))
    # 词语归类
    gl = sec(u, "词语归类")
    if gl:
        rows = []
        for l in gl.splitlines():
            k, v = l.split("：")
            chk(f"{k}：{v}"); rows.append([k.replace("式", ""), " · ".join(v.split())])
        all_w = "，".join(w for x in rows for w in x[1].split(" · "))
        sh.append(S("gl", LIB + ", the bunny sorts blank wooden cards into groups on the rug, the penguin helps",
                    "The bunny puts cards into neat groups; the penguin reads them aloud happily.",
                    [["柚", "词语归类：" + all_w + "。"], ["墨", "照着样子，我也会说！"]],
                    card={"head": "词语归类", "rows": rows, "free": True}))
    # 重要句子
    for sc2, ln2, card in D.get("sent", []):
        rows = []
        for t, x in card["rows"]:
            chk(x.replace("|", "")); ps = x.split("|")
            rows += [[t, ps[0]]] + [["", p] for p in ps[1:]]  # 第二行起标签留空
        sh.append(S("jz", sc2, "The bunny says the sentence with a smile; the penguin answers with his own sentence, gesturing happily.",
                    ln2, card={"head": "重要句子", "rows": rows, "free": True}))
    # 日积月累
    if D.get("poem"):
        (tt, dyn, au), scs, talk = D["poem"]
        body = sec(u, "日积月累").splitlines()
        assert body[0] == f"《{tt}》［{dyn}］{au}", body[0]
        for k in (1, 2):
            l = body[k]; chk(l)
            a, b = l.split("，")
            sh.append(S("rj", scs[k - 1], "The bunny recites slowly and gracefully; the penguin listens, then nods and explains.",
                        [["柚" if k == 1 else "墨", l], talk[k - 1]], card={"head": f"《{tt}》［{dyn}］{au}" if k == 1 else f"《{tt}》",
                                                         "rows": R(a + "，", b), "free": True}))
            chk(a); chk(b)
    for sc2, ln2, rs in D.get("words", []):
        rr = rs.split("|"); [chk(x) for x in rr]
        sh.append(S("rj", sc2, "The bunny reads slowly; the penguin answers with a big smile and a nod.",
                    ln2, card={"head": "日积月累", "rows": R(*rr), "free": True}))
    for sc2, ln2, x in D.get("xie", []):
        chk(x)
        sh.append(S("rj", sc2, "The bunny says the first half with a playful look; the penguin quickly answers the second half and laughs.",
                    ln2, card={"head": "日积月累 · 歇后语", "rows": R(*x.split("——")[:1], "——" + x.split("——")[1]), "free": True}))
    sh.append(bye(LIB, *D["byeB"]))
    save(n, u, f"第{CN[u - 1]}单元 词语句子", sh)


for u in range(1, 9):
    epA(u); epB(u)
tot = 0
for n in sorted(EPS):
    print(n, *EPS[n]); tot += EPS[n][1]
print("total shots", tot)
