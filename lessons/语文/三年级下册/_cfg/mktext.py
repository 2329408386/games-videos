"""三下 text.txt：从课文原文 md 切出各课。python3 mktext.py"""
import re, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
md = open("/root/candy/games/book/语文/人教版语文三年级下册课文原文.md").read()
units, cur, lessons = {}, None, []
for blk in re.split(r"(?m)^(?=## |### )", md):
    if blk.startswith("## "): cur = blk.split("\n")[0][3:].strip(); continue
    if not blk.startswith("### "): continue
    head, body = blk.split("\n", 1)
    m = re.match(r"### (\d+)\*? (.+)", head); n, title = int(m.group(1)), m.group(2).strip()
    units[n] = cur; lessons.append((n, title, body))
def paras(s):
    return [p.strip() for p in re.split(r"\n\s*\n", s) if p.strip()]
def poem(lines, k=2):
    return ["\n".join(lines[i:i + k]) for i in range(0, len(lines), k)]
out = {}
for n, title, body in lessons:
    ps = [p for p in paras(body) if not p.startswith("【译文】")]
    res = []
    if "#### " in body:
        for sec in re.split(r"(?m)^#### ", body)[1:]:
            st, rest = sec.split("\n", 1); sp = paras(rest)
            if sp and re.match(r"\[.\]", sp[0]):          # 古诗：《题》 [朝] 作者
                res.append(f"《{st.strip()}》 {sp[0]}"); res += poem(sp[1:])
            elif title == "童年的水墨画":
                res.append(st.strip()); res += poem(sp)
            else:
                res.append(st.strip()); res += sp
    elif title == "池子与河流":
        st = []
        for i, l in enumerate(ps):
            brk = (l.startswith("“") and not ps[i - 1].endswith("道，")) or l in ("河流的话果然应验。", "才能不利用就会衰退，")
            if brk or not st: st.append([l])
            else: st[-1].append(l)
        res = ["\n".join(s) for s in st]
    else:
        res = ps
    name = re.sub(r"[，、 ]", "_", title)
    d = f"{ROOT}/{n:02d}-{name}"; os.makedirs(d, exist_ok=True)
    open(f"{d}/text.txt", "w").write(f"{title}\n\n\n" + "\n\n".join(res) + "\n")
    # 校验：去空白后与 md 正文一致（去掉 #### 标记、作者行的格式、译文）
    strip = lambda s: re.sub(r"[\s#《》]", "", s)
    src = strip("\n".join(p for p in paras(body) if not p.startswith("【译文】")))
    assert strip("".join(res)) == src, (n, title)
    print(n, title, len(res), "段")
json.dump({str(k): v for k, v in units.items()}, open(f"{ROOT}/_units.json", "w"), ensure_ascii=False)
