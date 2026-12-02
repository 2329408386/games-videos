"""二下 shots.json 生成器。各单元镜头在 shots_uN.py 里：LESSONS[n] = dict(style, cast, shots=[(id, at, image, motion[, extra])])
at: int=句序号；(句, 词)=对准词；float=秒。用法：python3 mkshots.py [课号...]"""
import json, glob, os, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
TAIL = ", photorealistic, vertical 9:16 composition, no text, no letters, no captions, no watermark"
VSTYLE = ("Realistic live-action cinematic footage, smooth gentle camera movement, natural lifelike motion, no text, no subtitles. "
          "Audio: realistic natural ambient sound effects matching the scene (only sounds of things already visible in the scene, "
          "e.g. wind, rain, water, birds, footsteps, rustling leaves); no speech, no dialogue, no talking, no singing, no music; "
          "do not add fire, flames, smoke or any new objects that are not in the first frame")
LESSONS = {}
for f in sorted(glob.glob(f"{HERE}/shots_u*.py")):
    LESSONS.update(importlib.import_module(os.path.basename(f)[:-3]).LESSONS)
def at(a):
    if isinstance(a, float): return {"t": a}
    if isinstance(a, tuple): return {"s": a[0], "word": a[1]}
    return {"s": a}
def make(n):
    L = LESSONS[n]; d = glob.glob(f"{ROOT}/{n:02d}-*/")[0]
    out = {"style": L["style"] + TAIL, "video_style": L.get("video_style", VSTYLE), "cast": L.get("cast", {}), "shots": []}
    ids = set()
    for s in L["shots"]:
        sid, a, img, mo = s[:4]
        assert sid not in ids, sid; ids.add(sid)
        sh = {"id": sid, "at": at(a), "cast": [], "image": img, "motion": mo}
        if len(s) > 4: sh.update(s[4])
        out["shots"].append(sh)
    json.dump(out, open(d + "shots.json", "w"), ensure_ascii=False, indent=1)
    print("ok", n, len(out["shots"]), "shots")
for n in (map(int, sys.argv[1:]) if sys.argv[1:] else sorted(LESSONS)): make(n)
