"""四下 text.txt：从课文原文 md 切出各课。python3 mktext.py
md 是硬换行排版：散文段内换行直接拼接；诗歌（POEM）保留行。脚注 [^x] 与定义行、--- 分隔、作者行粗体标记去掉。"""
import re, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
md = open("/root/candy/games/book/语文/人教版语文四年级下册课文原文.md").read()
md = re.sub(r"(?m)^\[\^[^\]]+\]:.*\n?", "", md)      # 脚注定义
md = re.sub(r"\[\^[^\]]+\]", "", md)                  # 脚注标记
md = re.sub(r"(?m)^---\s*$", "", md)
md = re.sub(r"(?m)^>.*\n?", "", md)
md = re.sub(r"(?m)^<p></p>\s*$", "", md)                # 芦花鞋分节标记
FIX = {"开始交朋\n朋，打架": "开始交朋\n友，打架", "花萼F里": "花萼里", "#### 囊萤夜\n": "#### 囊萤夜读\n"}  # md 转录错误 → 课本原文（男子汉：交朋朋→交朋友；海的女儿：花萼F→花萼；囊萤夜→囊萤夜读）
for a, b in FIX.items():
    assert md.count(a) == 1, a; md = md.replace(a, b)
POEM = {1, 9, 10, 11, 12, 22}
units, cur, lessons = {}, None, []
for blk in re.split(r"(?m)^(?=## |### )", md):
    if blk.startswith("## "): cur = blk.split("\n")[0][3:].strip(); continue
    if not blk.startswith("### "): continue
    head, body = blk.split("\n", 1)
    m = re.match(r"### (\d+)\*? (.+)", head); n, title = int(m.group(1)), m.group(2).strip()
    units[n] = cur; lessons.append((n, title, body))
def paras(s, keep):
    out = []
    for p in re.split(r"\n\s*\n", s):
        p = p.strip()
        if not p: continue
        out.append(p if keep else re.sub(r"\s*\n\s*", "", p))
    return out
out = {}
for n, title, body in lessons:
    keep = n in POEM; res = []
    if "#### " in body:
        pre, *secs = re.split(r"(?m)^#### ", body)
        res += paras(pre, keep)
        for sec in secs:
            st, rest = sec.split("\n", 1); sp = paras(rest, keep)
            if sp and re.match(r"\*\*［.］", sp[0]):          # 古诗：《题》 ［朝］ 作者
                res.append(f"《{st.strip()}》 {sp[0].strip('*')}")
                lines = "\n".join(sp[1:]).split("\n")
                k = 1 if len(lines[0]) > 12 else 2
                res += ["\n".join(lines[i:i + k]) for i in range(0, len(lines), k)]
            else:
                res.append(st.strip()); res += sp
    else:
        res = paras(body, keep)
    name = re.sub(r"[“”]", "", re.sub(r"（.*?）", "", title)); name = re.sub(r"[，、 ·]", "_", name)
    d = f"{ROOT}/{n:02d}-{name}"; os.makedirs(d, exist_ok=True)
    open(f"{d}/text.txt", "w").write(f"{title}\n\n\n" + "\n\n".join(res) + "\n")
    strip = lambda s: re.sub(r"[\s#《》*]", "", s)
    assert strip("".join(res)) == strip(body), (n, title)
    print(n, title, len(res), "段", len(strip(body)), "字")
json.dump({str(k): v for k, v in units.items()}, open(f"{ROOT}/_units.json", "w"), ensure_ascii=False)
