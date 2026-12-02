"""多课同时生成：python3 engine/gen_multi.py --slots 2 <课目录> <课目录> ...

同一进程里同时生成 slots 课（共用 agnes.py 的按账号提交闸门），每课每个 key 1 个任务，
所以每个 key 同时最多 slots 个任务。一课生成完立刻在后台合成（--no-video，合成本身有全机锁，
同一时间只合成一课），并开始下一课，前一课收尾时 key 不会空着。
"""
import argparse
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import build_ai  # noqa: E402
import build  # noqa: E402
import agnes  # noqa: E402

_label = threading.local()
_print_lock = threading.Lock()


class _Prefixed:
    """按线程所属的课给每行输出加前缀 [课名]。"""

    def __init__(self, raw):
        self.raw = raw

    def write(self, s):
        # 每个线程先攒到换行再整行输出，print 分几次写也只加一次前缀
        buf = getattr(_label, "buf", "") + s
        *lines, rest = buf.split("\n")
        _label.buf = rest
        if not lines:
            return
        name = getattr(_label, "name", None)
        with _print_lock:
            for ln in lines:
                self.raw.write((f"[{name}] {ln}" if name and ln.strip() else ln) + "\n")
            self.raw.flush()

    def flush(self):
        self.raw.flush()


class _LabeledPool(ThreadPoolExecutor):
    """build_ai 内部开的线程池：把创建者所属的课名带进工作线程。"""

    def __init__(self, *a, **kw):
        name = getattr(_label, "name", None)

        def init():
            _label.name = name
        super().__init__(*a, initializer=init, **kw)


def gen_one(lesson, assemblies):
    lesson = os.path.abspath(lesson)
    name = os.path.basename(lesson)
    _label.name = name
    print(f"=== GEN {name} {time.strftime('%T')}")
    timing, _ = build.build_timing(lesson)
    print(f"  总时长 {timing['duration']:.1f}s")
    shots = build_ai.load_shots(lesson, timing)
    build_ai.gen_images(lesson, shots)
    build_ai.gen_videos(lesson, shots, wait_quota=True, workers=1)
    for sh in shots:
        if not sh.get("video"):
            sh["video"] = build_ai.cached_video(lesson, sh)
    missing = [s["id"] for s in shots if not s.get("video")]
    print("  生成完成" + (f"，缺视频：{missing}" if missing else "，全部镜头已有视频"))
    # 后台合成（子进程；合成函数里有全机锁，自动排队）
    log = open(os.path.join(lesson, ".cache", "assemble.log"), "w")
    p = subprocess.Popen([sys.executable, "-u", os.path.join(HERE, "build_ai.py"), lesson, "--no-video"],
                         cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    assemblies.append((name, lesson, p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lessons", nargs="+")
    ap.add_argument("--slots", type=int, default=2)
    a = ap.parse_args()
    agnes.ENV["AGNES_WORKERS"] = "1"          # 每课每个 key 1 个任务；slots 课叠加
    build_ai.ThreadPoolExecutor = _LabeledPool
    sys.stdout = _Prefixed(sys.stdout)
    assemblies = []

    def watch():
        done = set()
        while True:
            for name, lesson, p in list(assemblies):
                if name not in done and p.poll() is not None:
                    done.add(name)
                    tail = open(os.path.join(lesson, ".cache", "assemble.log")).read()
                    ok = "竖屏.mp4" in tail and "Traceback" not in tail
                    with _print_lock:
                        sys.stdout.raw.write(f"=== END {name} {time.strftime('%T')} {'OK' if ok else '合成出错，见 .cache/assemble.log'}\n")
                        sys.stdout.raw.flush()
            time.sleep(10)
    threading.Thread(target=watch, daemon=True).start()

    with ThreadPoolExecutor(a.slots) as ex:
        for f in [ex.submit(gen_one, l, assemblies) for l in a.lessons]:
            try:
                f.result()
            except Exception as e:  # 一课出错不影响其他课
                print(f"!!! 生成出错 Error: {e!r}")
    for _, _, p in assemblies:
        p.wait()
    time.sleep(11)
    print("ALL_VIDEOS_DONE")


if __name__ == "__main__":
    main()
