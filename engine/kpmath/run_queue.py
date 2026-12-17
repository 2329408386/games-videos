"""数学知识点视频批量出片队列：配音镜头生成并行（多集同时排队，Agnes 槽位跨进程共享），合成串行（动画渲染吃 CPU）。

用法（要用 setsid nohup 启动，免得会话结束被杀）：
  setsid nohup python3 -u engine/kpmath/run_queue.py knowledge/数学/三年级上册 [--gen 4] > /root/data/disk/logs/kpmath_queue.log 2>&1 &
  参数是册目录（下面所有 <单元>/epN_math.json）或若干个单元目录。已出片（output/ 里有或 output/.pushed.tsv 记录过）的集跳过。
每集日志：/root/data/disk/logs/kpmath/<单元>_epN.log；汇总（吻合度低的镜头）写在队列日志里。
"""
import argparse
import glob
import os
import queue
import re
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LOGS = "/root/data/disk/logs/kpmath"


def episodes(paths):
    out = []
    for p in paths:
        p = os.path.abspath(p)
        files = sorted(glob.glob(os.path.join(p, "ep*_math.json"))) or sorted(glob.glob(os.path.join(p, "*", "ep*_math.json")))
        for f in files:
            out.append((os.path.dirname(f), int(re.search(r"ep(\d+)_math", f).group(1))))
    return sorted(out)


def done(kdir, ep):
    import json
    cfg = json.load(open(os.path.join(kdir, f"ep{ep}_math.json"), encoding="utf-8"))
    rel = os.path.relpath(os.path.dirname(kdir), os.path.join(ROOT, "knowledge"))
    name = os.path.join("知识点", rel, f"{os.path.basename(kdir)}_{ep}{cfg['ep_title']}_竖屏.mp4")
    if os.path.exists(os.path.join(ROOT, "output", name)):
        return True
    pushed = os.path.join(ROOT, "output", ".pushed.tsv")
    return os.path.exists(pushed) and ("\t" + name + "\t") in open(pushed, encoding="utf-8").read()


def run(kdir, ep, extra, tag):
    log = os.path.join(LOGS, f"{os.path.basename(kdir)}_ep{ep}.log")
    with open(log, "a") as f:
        f.write(f"\n===== {time.strftime('%F %T')} {tag} =====\n")
        f.flush()
        r = subprocess.run([sys.executable, "-u", os.path.join(HERE, "build_kpmath.py"), kdir, "--ep", str(ep), *extra],
                           stdout=f, stderr=subprocess.STDOUT, cwd=ROOT)
    return r.returncode, log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--gen", type=int, default=4, help="同时生成配音镜头的集数")
    ap.add_argument("--retry", type=int, default=2, help="生成失败的集重新排队次数")
    a = ap.parse_args()
    os.makedirs(LOGS, exist_ok=True)
    eps = [e for e in episodes(a.paths) if not done(*e)]
    print(time.strftime("%F %T"), f"待做 {len(eps)} 集", flush=True)
    todo, ready, tries = queue.Queue(), queue.Queue(), {}
    for e in eps:
        todo.put(e)

    def gen_worker():
        while True:
            try:
                kdir, ep = todo.get_nowait()
            except queue.Empty:
                return
            name = f"{os.path.basename(kdir)} ep{ep}"
            print(time.strftime("%F %T"), "生成开始", name, flush=True)
            rc, log = run(kdir, ep, ["--gen-only"], "gen")
            txt = open(log, encoding="utf-8").read().rsplit("=====", 1)[-1]
            low = re.findall(r"(\S+)\s+吻合度 ([\d.]+).*←", txt)
            print(time.strftime("%F %T"), "生成" + ("完成" if rc == 0 else f"失败 rc={rc}"), name,
                  ("吻合度低: " + ", ".join(f"{i}={s}" for i, s in low)) if low else "", flush=True)
            if rc == 0:
                ready.put((kdir, ep))
            elif tries.get((kdir, ep), 0) < a.retry:  # 服务端偶发 upload_failed 等：已成功的镜头有缓存，重跑只补缺的
                tries[(kdir, ep)] = tries.get((kdir, ep), 0) + 1
                todo.put((kdir, ep))

    gens = [threading.Thread(target=gen_worker) for _ in range(a.gen)]
    for t in gens:
        t.start()
    n_ok = n_fail = 0
    while any(t.is_alive() for t in gens) or not ready.empty():
        try:
            kdir, ep = ready.get(timeout=20)
        except queue.Empty:
            continue
        name = f"{os.path.basename(kdir)} ep{ep}"
        print(time.strftime("%F %T"), "合成开始", name, flush=True)
        rc, log = run(kdir, ep, [], "assemble")
        tail = open(log, encoding="utf-8").read().strip().splitlines()[-1]
        print(time.strftime("%F %T"), "合成" + ("完成" if rc == 0 else f"失败 rc={rc}"), name, "|", tail[-120:], flush=True)
        if rc != 0 and tries.get((kdir, ep, "asm"), 0) < a.retry:
            # 合成失败（如合成时发现缺镜头、补生成卡在服务端排队被手动停掉）：退回生成队列，补齐镜头后再合成，不要堵住后面的集
            tries[(kdir, ep, "asm")] = tries.get((kdir, ep, "asm"), 0) + 1
            todo.put((kdir, ep))
            if not any(t.is_alive() for t in gens):
                gens.append(threading.Thread(target=gen_worker)); gens[-1].start()
            continue
        n_ok += rc == 0
        n_fail += rc != 0
    print(time.strftime("%F %T"), f"全部结束：成功 {n_ok}，失败 {n_fail}", flush=True)


if __name__ == "__main__":
    main()
