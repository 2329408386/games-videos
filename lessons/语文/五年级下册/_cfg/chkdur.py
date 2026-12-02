"""查镜头时长：python3 chkdur.py [课号...]，列出 >15.6s 或 <1.5s 的镜头"""
import sys, os, glob, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, "/root/candy/games-videos/engine"); import build_ai
for n in (map(int, sys.argv[1:]) if sys.argv[1:] else (19, 20, 21, 22, 23)):
    d = glob.glob(f"{ROOT}/{n:02d}-*/")[0]
    if not os.path.exists(d + "timing.json"): print(n, "no timing"); continue
    tm = json.load(open(d + "timing.json"))
    try:
        sh = build_ai.load_shots(d, tm)
    except Exception as e:
        print(n, "ERR", e); continue
    bad = [(s["id"], s["dur"]) for s in sh if s["dur"] > 15.6 or s["dur"] < 1.5]
    print(n, os.path.basename(d[:-1]), f"{tm['duration']:.0f}s", len(sh), "shots", "max %.1f" % max(s["dur"] for s in sh), bad or "")
