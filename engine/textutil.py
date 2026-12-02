"""课文文本解析：text.txt → 标题 / 作者 / 段落 / 句子。只切分，绝不改字。

text.txt 格式：
    第1行：标题
    第2行：作者（可空行表示无作者）
    空行
    正文段落，段与段之间空一行
"""
import re

SENT_END = set("。！？!?…；")
CLOSE = set("”’」』）)")
OPEN_Q = set("“‘「『")


def read_lesson(path):
    raw = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    lines = raw.split("\n")
    title = lines[0].strip()
    author = lines[1].strip() if len(lines) > 1 else ""
    body = "\n".join(lines[2:]).strip()
    paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    return {"title": title, "author": author, "paragraphs": paras}


def split_sentences(para):
    """按句末标点切句；引号内部不切；连续的句末标点（……、！”）归入同一句。
    返回的句子拼接后与原段落（去掉首尾空白）完全一致，空白也保留在句中。"""
    out, buf, depth, i = [], "", 0, 0
    n = len(para)
    while i < n:
        c = para[i]
        buf += c
        if c in OPEN_Q:
            depth += 1
        elif c in CLOSE and depth > 0:
            depth -= 1
        if c in SENT_END or (c in CLOSE and depth == 0 and len(buf) > 1 and buf[-2] in SENT_END):
            # 吞掉后续的句末标点和右引号
            j = i + 1
            while j < n and (para[j] in SENT_END or para[j] in CLOSE):
                if para[j] in CLOSE:
                    if depth > 0:
                        depth -= 1
                buf += para[j]
                j += 1
            i = j
            if depth == 0:
                out.append(buf)
                buf = ""
            continue
        i += 1
    if buf.strip():
        out.append(buf)
    # 句首空白挪到上一句末尾（不丢字符，便于显示）
    fixed = []
    for s in out:
        m = re.match(r"^(\s+)", s)
        if m and fixed:
            fixed[-1] += m.group(1)
            s = s[len(m.group(1)):]
        fixed.append(s)
    assert "".join(fixed) == para, "切句后与原文不一致"
    return fixed


def norm(s):
    return re.sub(r"\s", "", s)


PUNCT = set("，、。！？；：…“”‘’「」『』（）《》—·,.!?;:()\"' ")


def split_display(sentence, max_chars):
    """把一句切成若干字幕行（只在标点后切），每行尽量 ≤ max_chars 个字。"""
    parts, buf = [], ""
    n = len(sentence)
    for i, c in enumerate(sentence):
        buf += c
        nxt = sentence[i + 1] if i + 1 < n else ""
        # 逗号类标点后可断；句号/叹号/问号/省略号后也可断（引号里的多句台词），
        # 但后面紧跟的标点（”、……、！”）留在同一行
        prv = sentence[i - 1] if i else ""
        if c == "\n" or c in "，、；：" or (c in "。！？…" and nxt not in PUNCT and nxt not in "…") \
                or (c in "”’" and prv in "。！？…" and nxt and nxt not in PUNCT):
            parts.append(buf)
            buf = ""
    if buf:
        parts.append(buf)
    # 仍然过长的片段（中间没有标点）按字数硬切，保证一行放得下
    hard = []
    for p_ in parts:
        while len(norm(p_)) > 24:  # 极长且无标点：对半切；略长的行交给字幕缩小字号
            h_ = len(p_) // 2
            hard.append(p_[:h_])
            p_ = p_[h_:]
        hard.append(p_)
    parts = hard
    lines, cur = [], ""
    for p in parts:
        # 诗行之间的换行（\n）必须分成两条字幕：ASS 里原样的换行会把事件截断，后半句丢失（2026-11-25）
        if cur and (len(norm(cur + p)) > max_chars or cur.endswith("\n")):
            lines.append(cur)
            cur = p
        else:
            cur += p
    if cur:
        lines.append(cur)
    # 尾部只有标点的行并回上一行
    merged = []
    for ln in lines:
        if merged and all(ch in PUNCT for ch in ln):
            merged[-1] += ln
        else:
            merged.append(ln)
    assert "".join(merged) == sentence
    return merged
