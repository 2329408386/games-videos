"""知识点内容逐字校验：画面/朗读里的知识内容必须原样出自 source.md（主持人串词不校验）。"""
import os
import re


def _norm(s):
    return re.sub(r"\*\*|\s", "", s)


def check(kdir, cfg):
    md = _norm(open(os.path.join(kdir, "source.md"), encoding="utf-8").read())
    errs = []

    def need(s, where):
        if _norm(s) not in md:
            errs.append(f"[{where}] 原文里找不到：{s}")

    need(cfg["lesson_title"], "课题")
    for b in cfg["beats"]:
        if b.get("theme"):
            need(b["theme"], "主题")
        ty, items = b["type"], b.get("items", [])
        for it in items:
            if ty == "words":
                need(f"{it[0]}（{it[1]}）", ty)
            elif ty == "chars":
                need(f"|{it[0]}|{it[1]}|", ty)
            elif ty == "pairs":
                need(f"{it['a'][0]}（{it['a'][1]}）—{it['b'][0]}（{it['b'][1]}）", ty)
            elif ty == "polyphone":
                need(f"{it['char']}：{it['reads']}", ty)
                need(it["sentence"], ty)
            elif ty == "quiz":
                need(it["a"], ty)
            elif ty in ("synant",):
                need(f"{it[0]}—{it[1]}", ty)
            elif ty == "bank":
                need(it["title"], ty)
                for w in it["words"]:
                    need(w, ty)
            elif ty == "match":
                need(f"（{it[0]}）的{it[1]}", ty)
            elif ty == "define":
                need(f"|{it[0]}|{it[1]}|", ty)
                if it[2] and it[2] != "—":
                    need(it[2], ty)
            elif ty in ("parallel", "theme"):
                need(it if isinstance(it, str) else it["text"], ty)
            elif ty == "mindmap":
                for line in it if isinstance(it, list) else [it]:
                    need(line, ty)
    if errs:
        raise SystemExit("内容校验失败：\n  " + "\n  ".join(errs))
    print("  ✔ 内容校验通过（知识点与 source.md 一致）")
