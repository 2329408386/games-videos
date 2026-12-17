"""打印带句序号的正文：python3 dump.py 课号..."""
import sys, glob, os
sys.path.insert(0, "/root/candy/games-videos/engine"); import textutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for n in map(int, sys.argv[1:]):
    d = glob.glob(f"{ROOT}/{n:02d}-*/")[0]; L = textutil.read_lesson(d + "text.txt"); i = 0
    print("=====", n, L["title"])
    for p in L["paragraphs"]:
        print("¶", end="")
        for s in textutil.split_sentences(p): print(f"[{i}]{s.replace(chr(10), '/')}", end=""); i += 1
        print()
