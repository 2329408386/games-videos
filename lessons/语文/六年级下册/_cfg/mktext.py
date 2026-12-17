r"""六下 text.txt：从课文原文 md 切出各课。python3 mktext.py [课号...]
散文：md 每个非空行一段（**梗概** 这类小标题也算一段，表格每行两格连成一段，去掉表头）；去掉【译文】整节。
古诗（3、10 课、18=古诗词诵读）：每首 `《题》 作者行`，下面诗句两行一段（一行里已有逗号的一行一段；三行一节的整节一段）。"""
import re, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
md = open("/root/candy/games/book/语文/人教版语文六年级下册课文原文.md").read().replace("\\*", "*")
main, recite = md.split("## 古诗词诵读")
units, cur, lessons = {}, None, {}
for blk in re.split(r"(?m)^(?=## |### )", main):
    if blk.startswith("## "): cur = blk.split("\n")[0][3:].strip(); continue
    if not blk.startswith("### "): continue
    head, body = blk.split("\n", 1)
    m = re.match(r"### (\d+)\*? (.+)", head); n, title = int(m.group(1)), m.group(2).strip()
    units[n] = cur; lessons[n] = (title, body)
units[18] = "古诗词诵读"
def poem(title, author, lines_blocks):
    out = [f"《{title}》 {author}"]
    for blk in lines_blocks:
        if any("，" in l[:-1] for l in blk) and all(len(l) > 8 for l in blk): out += blk; continue
        if len(blk) == 3: out.append("\n".join(blk)); continue
        out += ["\n".join(blk[i:i + 2]) for i in range(0, len(blk), 2)]
    return out
def parse_poem(body):
    """body：作者行 + 诗；可选小序（不以句读换行的整句）。返回 author, [小序], blocks"""
    blocks = [[l.strip() for l in b.split("\n") if l.strip()] for b in re.split(r"\n\s*\n", body.strip())]
    blocks = [b for b in blocks if b and not b[0].startswith(">")]
    author = blocks.pop(0)[0]
    pre = []
    if len(blocks[0]) == 1 and len(blocks) > 1 and len(blocks[0][0]) > 12: pre = blocks.pop(0)
    return author, pre, blocks
def poems_of(body):
    res = []
    for b in re.split(r"(?m)^#### ", body)[1:]:
        t, rest = b.split("\n", 1); a, pre, bl = parse_poem(rest); res += poem(t.strip(), a, bl)[:1] + pre + poem(t.strip(), a, bl)[1:]
    return res
def prose(body):
    body = re.sub(r"【译文】.*?(?=^#### |\Z)", "", body, flags=re.S | re.M)
    out = []
    for l in body.split("\n"):
        l = l.strip()
        if not l or l.startswith(">") or re.match(r"\|\s*-", l) or l == "| 坏处 | 好处 |": continue
        if l.startswith("|"): l = "".join(c.strip() for c in l.strip("|").split("|"))
        out.append(re.sub(r"^#### |\*\*", "", l))
    return out
def get(n):
    if n == 18:
        res = []
        for b in re.split(r"(?m)^### ", recite)[1:]:
            h, rest = b.split("\n", 1); t = re.sub(r"^\d+ ", "", h.strip()); a, pre, bl = parse_poem(rest)
            p = poem(t, a, bl); res += p[:1] + pre + p[1:]
        return "古诗词诵读", res, recite
    title, body = lessons[n]
    return title, (poems_of(body) if n in (3, 10) else prose(body)), body
want = list(map(int, sys.argv[1:])) or range(1, 19)
strip = lambda s: re.sub(r"[\s#*|《》\-]|坏处|好处|\[|\]|^\d+ ", "", s)
for n in want:
    title, res, body = get(n)
    d = f"{ROOT}/{n:02d}-{re.sub(r'（节选）', '', title)}"; os.makedirs(d, exist_ok=True)
    open(f"{d}/text.txt", "w").write(f"{title}\n\n\n" + "\n\n".join(res) + "\n")
    src = re.sub(r"【译文】.*?(?=^#### |\Z)", "", body, flags=re.S | re.M)
    src = re.sub(r"(?m)^>.*$|^### \d+\*? |^\d+ ", "", src)
    a, b = strip(src), strip("".join(res) if n not in (3, 10, 18) else "".join(res))
    if a != b:
        i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
        print("DIFF", n, a[i-10:i+20], "|", b[i-10:i+20])
    print(n, title, len(res), "段", len(a), "字")
json.dump({str(k): v for k, v in units.items()}, open(f"{ROOT}/_units.json", "w"), ensure_ascii=False)
