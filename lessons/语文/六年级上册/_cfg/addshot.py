"""在 shots_uN.py 里某个镜头后插入新镜头：addshot.py 文件 'after_id|id|at|image|motion' ..."""
import sys, re
f = sys.argv[1]; src = open(f).read()
for spec in sys.argv[2:]:
    after, sid, at, img, mo = spec.split("|")
    m = re.search(r'^(\s*)\("%s",.*\n' % re.escape(after), src, re.M)
    assert m, after
    line = f'{m.group(1)}("{sid}", {at}, "{img}", "{mo}"),\n'
    src = src[:m.end()] + line + src[m.end():]
open(f, "w").write(src)
