LESSONS = {}

LESSONS[8] = dict(  # 神州谣
    style="Cinematic aerial film still of China's majestic landscapes, natural light",
    shots=[
        ("01_title", 0.0, "Majestic Chinese mountains and rivers at sunrise", "Slow aerial glide"),
        ("02_china", 0, "Guilin karst peaks and the Li River like a landscape painting", "Slow aerial glide"),
        ("03_yellow", 1, "The Yellow River rushing through a canyon and the Yangtze surging through gorges, split by mountains", "Water rushes"),
        ("06_everest", (1, "长城"), "The Great Wall winding over mountain ridges, the snowy peak of Mount Everest towering in the far distance", "Clouds drift"),
        ("07_taiwan", 2, "The green coast and mountains of Taiwan island seen across the sea", "Waves roll"),
        ("08_one", (2, "与大陆"), "The strait sea at sunrise, golden light linking both shores", "Waves sparkle"),
        ("09_ethnic", 3, "Children of many Chinese ethnic groups in traditional costumes holding hands and smiling", "They smile"),
        ("10_prosper", (3, "齐奋发"), "A modern Chinese city skyline and bridges at sunrise", "Slow aerial glide"),
        ("11_end", -3.0, "Aerial view of Chinese mountains and rivers in golden light", "Slow pull back"),
    ])

LESSONS[9] = dict(  # 传统节日
    style="Cinematic film still, Chinese traditional festival, warm atmosphere",
    cast={"kids": "Chinese children in warm long-sleeved festive clothes"},
    shots=[
        ("01_title", 0.0, "Red lanterns glowing under the eaves of a courtyard", "Lanterns sway"),
        ("02_spring", 0, "{kids} pasting red paper-cut flower patterns on a window, laughing", "They laugh"),
        ("03_firecracker", (0, "放鞭炮"), "Strings of red firecrackers hanging by a doorway, {kids} covering their ears happily", "They giggle"),
        ("04_lantern", 1, "Plain round red and yellow lanterns with no writing strung over a crowded old street at the Lantern Festival, no banners, no signs, no characters", "Crowds stroll"),
        ("05_qingming", 2, "A family sweeping an old grave on a green hillside in fine drizzle", "Rain falls"),
        ("06_dragon", 3, "Dragon boats racing on a river", "They race"),
        ("07_zongzi", (3, "粽子"), "Zongzi rice dumplings and bundles of mugwort on a table", "Steam rises"),
        ("08_qixi", 4, "Many magpies flying across the starry Milky Way at night", "Birds fly"),
        ("09_moon", 5, "A family eating mooncakes in a courtyard under a full moon", "They eat"),
        ("10_chongyang", 6, "{kids} helping grandparents climb a hill with golden chrysanthemums", "They climb"),
        ("11_newyear", 7, "A whole family gathered at a big New Year's Eve dinner, plain red lanterns, bare walls with no couplets, no characters, no writing", "They toast"),
        ("12_end", -3.0, "Red lanterns glowing on a snowy night", "Snow falls"),
    ])

LESSONS[10] = dict(  # “贝”的故事
    style="Cinematic film still, natural light, rich detail",
    cast={"people": "ancient Chinese people of the Shang dynasty in simple hemp robes"},
    shots=[
        ("01_title", 0.0, "Beautiful seashells on wet sand", "Waves wash"),
        ("02_shell", 0, "A clam on the seabed slowly opening its shell", "It opens"),
        ("03_open", 1, "An empty bivalve shell with its two halves spread open like wings", "Slow push in"),
        ("04_decor", 2, "{people} wearing necklaces of white cowrie shells", "They smile"),
        ("05_money", 3, "{people} at an ancient market, one paying with a handful of small white cowrie seashells", "They trade"),
        ("06_coins", 4, "A pile of ancient cowrie shells in a bronze bowl", "Slow push in"),
        ("07_end", -3.0, "Cowrie shells glowing in sunlight", "Light glints"),
    ])

LESSONS[11] = dict(  # 中国美食
    style="Cinematic food film still, a Chinese home kitchen table, warm light",
    shots=[
        ("01_title", 0.0, "A table full of Chinese home-cooked dishes", "Steam rises"),
        ("02_veg", 0, "Three plates on a table: cold spinach salad, golden pan-fried tofu and glossy braised eggplant", "Steam rises"),
        ("05_duck", 1, "A crisp sliced roast duck beside a bowl of Sichuan boiled fish in red chilli broth", "Steam rises"),
        ("07_lamb", 2, "Stir-fried lamb with scallions beside a pot of chicken stewed with mushrooms", "Steam rises"),
        ("09_staple", 3, "Steamed dumplings, noodles with soybean paste, millet porridge and egg fried rice on a table", "Steam rises"),
        ("13_end", -3.0, "A family happily eating dinner together", "They eat"),
    ])

LESSONS[12] = dict(  # 彩色的梦
    style="Cinematic dreamy film still, magical realism, bright colours",
    cast={"girl": "a seven-year-old Chinese girl in a yellow long-sleeved dress"},
    shots=[
        ("01_title", 0.0, "A handful of colourful pencils", "Slow push in"),
        ("02_dream", 0, "{girl} holding a big bunch of colour pencils, smiling", "She smiles"),
        ("03_case", 1, "Colour pencils lying in an open pencil case", "Slow push in"),
        ("04_paper", (1, "一打开"), "Colour pencils skipping across white paper, leaving colourful strokes", "Pencils dance"),
        ("05_grass", 2, "A big green lawn spreading out under the sun", "Grass sways"),
        ("06_flowers", 3, "Big red wildflowers blooming", "Flowers sway"),
        ("07_sky", 4, "A vast clear transparent blue sky", "Very gentle motion"),
        ("08_forest", 5, "Snow pines in a lush green forest, small birds singing", "Birds sing"),
        ("09_sun", 6, "A cottage chimney with a big red apple-like sun just above it", "The sun glows"),
        ("10_pencil", 7, "Colour pencils glowing softly in a forest like little fairies", "They glow"),
        ("11_dreamland", 8, "A dreamy landscape of fruit trees, purple grapes and a flowing stream", "Water flows"),
        ("12_end", -4.0, "{girl} drawing happily at a table", "She draws"),
    ])

LESSONS[13] = dict(  # 一匹出色的马
    style="Cinematic film still, Chinese countryside riverside on a spring evening, warm light",
    cast={"sister": "a five-year-old Chinese girl in a pink long-sleeved dress",
          "me": "an eight-year-old Chinese boy in a blue jacket and trousers",
          "mom": "a Chinese mother in a beige cardigan", "dad": "a Chinese father in a grey jacket"},
    shots=[
        ("01_title", 0.0, "A long thin willow branch on a riverside path", "Gentle breeze"),
        ("02_walk", 0, "{mom} holding {sister}'s hand and {dad} holding {me}'s hand, walking", "They walk"),
        ("03_river", 1, "The family walking along a small river", "They walk"),
        ("04_water", 2, "Green river water rippling in the breeze", "Water ripples"),
        ("05_willow", 3, "Willow leaves brushing the parents' hair, the children laughing", "They laugh"),
        ("06_field", 4, "Green fields like a soft carpet beside the path", "Grass sways"),
        ("07_beauty", 5, "Beautiful spring outskirts in sunset light", "Slow pan"),
        ("08_reluct", 6, "{mom}, {dad}, {me} and {sister} strolling slowly along the riverbank, looking around", "They walk"),
        ("09_carry", 7, "{sister} asking {mom} to carry her", "She pleads"),
        ("10_no", 8, "{mom} shaking her head gently", "She shakes her head"),
        ("11_dad", 9, "{sister} turning to {dad}", "She turns"),
        ("12_branch", 10, "{dad} picking up a long thin willow branch from under a willow tree", "He picks it up"),
        ("13_give", (10, "递给"), "{dad} handing the willow branch to {sister}", "He hands it over"),
        ("14_ride", 11, "{sister} riding the willow branch like a hobby horse, skipping ahead", "She skips"),
        ("15_home", 12, "{sister} waiting at the front door, laughing", "She laughs"),
        ("16_end", -4.0, "A willow branch leaning by a house door at dusk", "Slow pull back"),
    ])

LESSONS[14] = dict(  # 枫树上的喜鹊
    style="Cinematic film still, a Chinese riverside village with a ferry crossing in summer, morning light; the big maple tree has lush green summer leaves, never red",
    cast={"boy": "an eight-year-old Chinese village boy in a blue jacket and trousers"},
    shots=[
        ("01_title", 0.0, "A big maple tree by a village ferry crossing", "Leaves sway"),
        ("02_tree", 0, "A huge maple tree beside a ferry landing", "Leaves sway"),
        ("03_umbrella", 1, "The maple tree spreading like a big green parasol", "Leaves sway"),
        ("04_shade", 2, "Green shade covering the ferry landing", "Light dapples"),
        ("05_nest", 3, "A magpie nest high in the maple tree", "Slow push in"),
        ("06_look", 4, "{boy} looking up at the nest", "He looks up"),
        ("07_aunt", 5, "A magpie perched by the nest looking down", "It tilts its head"),
        ("08_like", 6, "{boy} smiling under the tree", "He smiles"),
        ("09_ferry", 7, "{boy} with a bamboo pole by a small ferry boat", "He pushes off"),
        ("10_chicks", (7, "发现"), "Six baby magpies in the nest", "They stir"),
        ("11_brothers", 8, "Baby magpies opening their beaks", "They chirp"),
        ("12_visit", 9, "{boy} under the maple tree looking up", "He looks up"),
        ("13_grow", 10, "Growing magpie chicks in the nest", "They flap"),
        ("14_teach", 11, "A mother magpie by the nest teaching her chicks", "She calls"),
        ("15_que", 12, "A mother magpie calling", "She calls"),
        ("16_learn", 15, "Magpie chicks calling", "They chirp"),
        ("17_sunrise", 16, "The sun rising behind a hill across the river", "The sun rises"),
        ("18_point", (16, "我看见"), "A mother magpie facing the rising sun beside the nest", "She turns"),
        ("18b_listen", 17, "{boy} listening under the tree, head tilted", "He listens"),
        ("19_answer", 18, "Magpie chicks calling happily", "They chirp"),
        ("19b_sun", 19, "Magpie chicks on the nest edge facing the bright rising sun", "They flutter"),
        ("20_happy", 20, "{boy} smiling under the maple tree", "He smiles"),
        ("21_end", -4.0, "The maple tree at the ferry in morning light", "Slow pull back"),
    ])
