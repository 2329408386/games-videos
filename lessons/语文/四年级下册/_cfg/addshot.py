"""在 shots_uN.py 里某个镜头后插入新镜头：addshot.py 文件 课号 'after_id|id|at|image|motion' ...（只在该课的 LESSONS[n] 段里找 after_id）"""
import sys, re
f, n = sys.argv[1], int(sys.argv[2]); src = open(f).read()
for spec in sys.argv[3:]:
    after, sid, at, img, mo = spec.split("|")
    st = src.index(f"LESSONS[{n}] = dict(")
    nx = src.find("\nLESSONS[", st + 1); en = nx if nx > 0 else len(src)
    m = re.compile(r'^(\s*)\("%s",.*\n' % re.escape(after), re.M).search(src, st, en)
    assert m, after
    line = f'{m.group(1)}("{sid}", {at}, "{img}", "{mo}"),\n'
    src = src[:m.end()] + line + src[m.end():]
open(f, "w").write(src)
