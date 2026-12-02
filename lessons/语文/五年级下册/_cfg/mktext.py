r"""五下 text.txt：从课文原文 md 切出各课。python3 mktext.py [课号...]
md 每段一行。去掉：转义 \*、◇ 项目符号、【译文】（课本正文没有译文）。"""
import re, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
md = open("/root/candy/games/book/语文/人教版语文五年级下册课文原文.md").read().replace("\\*", "*")
units, cur, lessons = {}, None, {}
for blk in re.split(r"(?m)^(?=## |### )", md):
    if blk.startswith("## "): cur = blk.split("\n")[0][3:].strip(); continue
    if not blk.startswith("### "): continue
    head, body = blk.split("\n", 1)
    m = re.match(r"### (\d+)\*? (.+)", head); n, title = int(m.group(1)), m.group(2).strip()
    units[n] = cur; lessons[n] = (title, body)
def paras(s):
    out = []
    for p in re.split(r"\n\s*\n", s):
        p = p.strip()
        if not p or p.startswith("【译文】"): continue
        p = re.sub(r"^#### ", "", p).lstrip("◇")
        out.append(re.sub(r"\s*\n\s*", "", p))
    return out
want = list(map(int, sys.argv[1:])) or [20, 21, 22, 23]
for n in want:
    title, body = lessons[n]; res = paras(body)
    d = f"{ROOT}/{n:02d}-{title}"; os.makedirs(d, exist_ok=True)
    open(f"{d}/text.txt", "w").write(f"{title}\n\n\n" + "\n\n".join(res) + "\n")
    strip = lambda s: re.sub(r"[\s#◇*]", "", s)
    src = strip(re.sub(r"【译文】.*", "", body))
    assert strip("".join(res)) == src, (n, title)
    print(n, title, len(res), "段", len(src), "字")
json.dump({str(k): v for k, v in units.items()}, open(f"{ROOT}/_units.json", "w"), ensure_ascii=False)
