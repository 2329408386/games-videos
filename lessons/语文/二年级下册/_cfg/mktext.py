"""二下 text.txt：从课文原文 md 切出各课（识字 1–4 编为 8–11，课文 8–24 顺延为 12–28）。python3 mktext.py
诗歌（POEM）保留行；作者行、** 小标题标记去掉；第 7 课末尾“（本文根据……改写。）”是出处说明，不属于课文，去掉。
同时建 .cache/gen、.cache/ai_build 到数据盘的软链。"""
import re, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
VOL = "二年级下册"
md = open("/root/candy/games/book/语文/人教版语文二年级下册课文原文.md").read()
md = re.sub(r"(?m)^>.*\n?", "", md)
NOTE = "（本文根据苏霍姆林斯基作品改写。）"
assert md.count(NOTE) == 1; md = md.replace(NOTE, "")
units, cur, lessons, seq = {}, None, [], 0
for blk in re.split(r"(?m)^(?=## |### )", md):
    if blk.startswith("## "): cur = blk.split("\n")[0][3:].strip(); continue
    if not blk.startswith("### "): continue
    head, body = blk.split("\n", 1)
    m = re.match(r"### (\d+)\*? (.+)", head); seq += 1; title = m.group(2).strip()
    units[seq] = cur.split(" · ")[0]; lessons.append((seq, title, body))
assert seq == 28, seq
POEM = {1, 5, 8, 9, 12, 18, 20}
def paras(s, keep):
    out = []
    for p in re.split(r"\n\s*\n", s):
        p = p.strip()
        if not p: continue
        p = p.strip("*") if re.fullmatch(r"\*\*[^*]+\*\*", p) else p
        out.append(p if keep else re.sub(r"\s*\n\s*", "", p))
    return out
for n, title, body in lessons:
    keep = n in POEM; res = []
    if "#### " in body:
        pre, *secs = re.split(r"(?m)^#### ", body)
        res += paras(pre, keep)
        for sec in secs:
            st, rest = sec.split("\n", 1)
            am = re.match(r"\s*(\[.\] \S+)\n", rest)
            if am:                                   # 古诗：《题》 [朝] 作者，两行一段
                res.append(f"《{st.strip()}》 {am.group(1)}")
                lines = [l.strip() for l in rest[am.end():].strip().split("\n") if l.strip()]
                res += ["\n".join(lines[i:i + 2]) for i in range(0, len(lines), 2)]
            else:
                res.append(st.strip()); res += paras(rest, keep)
    else:
        res = paras(body, keep)
    name = re.sub(r"[“”]", "", re.sub(r"（.*?）", "", title)); name = re.sub(r"[，、 ·]", "_", name)
    d = f"{ROOT}/{n:02d}-{name}"; os.makedirs(d + "/.cache", exist_ok=True)
    for sub, base in (("gen", "gv-gen"), ("ai_build", "gv-build")):
        tgt = f"/root/data/disk/{base}/语文/{VOL}/{n:02d}-{name}"; os.makedirs(tgt, exist_ok=True)
        if not os.path.lexists(f"{d}/.cache/{sub}"): os.symlink(tgt, f"{d}/.cache/{sub}")
    open(f"{d}/text.txt", "w").write(f"{title}\n\n\n" + "\n\n".join(res) + "\n")
    strip = lambda s: re.sub(r"[\s#《》*]", "", s)
    assert strip("".join(res)) == strip(body), (n, title)
    print(n, title, units[n], len(res), "段", len(strip(body)), "字")
json.dump({str(k): v for k, v in units.items()}, open(f"{ROOT}/_units.json", "w"), ensure_ascii=False)
