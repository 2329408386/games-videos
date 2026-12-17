"""在某镜头后面插入新镜头：addshot.py 文件 后面的id '("新id", at, "image", "motion"),' ..."""
import sys, re
f, after, *new = sys.argv[1:]
s = open(f).read()
m = re.search(r'\n( *)\("%s",.*\n' % re.escape(after), s)
assert m, after
ins = "".join(m.group(1) + n + "\n" for n in new)
s = s[:m.end()] + ins + s[m.end():]
open(f, "w").write(s)
