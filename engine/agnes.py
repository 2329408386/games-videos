"""Agnes AI 接口客户端：文生图 / 图生视频，结果按请求内容 hash 缓存（重跑不重复扣费）。
key 从仓库根目录 .env 读取（AGNES_API_KEY / AGNES_BASE），.env 不进 git。"""
import hashlib
import json
import os
import time
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _env():
    env = {}
    p = os.path.join(ROOT, ".env")
    if os.path.exists(p):
        for ln in open(p, encoding="utf-8"):
            if "=" in ln and not ln.lstrip().startswith("#"):
                k, v = ln.strip().split("=", 1)
                env[k] = v
    env.update({k: v for k, v in os.environ.items() if k.startswith("AGNES_")})
    return env


ENV = _env()

# 直连绕过本机 mihomo（TUN 全局模式时代理出口连不上 api.agnes-ai.cn，2026-12-02）：
# .env 写 AGNES_DIRECT_HOSTS=agnes-ai.cn（逗号分隔的域名后缀），这些域名用阿里 DoH 解析真实 IP、
# socket 绑定物理网卡 AGNES_DIRECT_IFACE（默认 eth0）直连，其余流量照常走代理。
import socket as _sock
_DIRECT = [h.strip() for h in ENV.get("AGNES_DIRECT_HOSTS", "").split(",") if h.strip()]
if _DIRECT:
    _IFACE = ENV.get("AGNES_DIRECT_IFACE", "eth0").encode()
    _DOH = "223.5.5.5"
    _dns, _orig_cc = {}, _sock.create_connection

    def _is_direct(host):
        return host == _DOH or any(host == h or host.endswith("." + h) for h in _DIRECT)

    def _resolve(host):
        hit = _dns.get(host)
        if hit and hit[1] > time.time():
            return hit[0]
        with urllib.request.urlopen(f"https://{_DOH}/resolve?name={host}&type=A", timeout=15) as r:
            ans = [a for a in json.loads(r.read()).get("Answer", []) if a.get("type") == 1]
        if not ans:
            raise OSError(f"DoH 解析失败: {host}")
        _dns[host] = (ans[0]["data"], time.time() + 300)
        return ans[0]["data"]

    def _direct_cc(address, timeout=_sock._GLOBAL_DEFAULT_TIMEOUT, source_address=None, **kw):
        host, port = address[0], address[1]
        if not _is_direct(host):
            return _orig_cc(address, timeout, source_address, **kw)
        ip = host if host == _DOH else _resolve(host)
        s = _sock.socket(_sock.AF_INET, _sock.SOCK_STREAM)
        try:
            s.setsockopt(_sock.SOL_SOCKET, _sock.SO_BINDTODEVICE, _IFACE)
            if timeout is not _sock._GLOBAL_DEFAULT_TIMEOUT:
                s.settimeout(timeout)
            s.connect((ip, port))
            return s
        except Exception:
            s.close()
            raise

    _sock.create_connection = _direct_cc
    # 环境里设了 HTTPS_PROXY 时 urllib 会先连代理端口，直连补丁就失效（2026-12-03 tmux 重启后出现）：把直连域名加进 no_proxy
    for _k in ("no_proxy", "NO_PROXY"):
        _cur = os.environ.get(_k, "")
        os.environ[_k] = ",".join([x for x in [_cur] + _DIRECT + [_DOH] if x])

BASE =ENV.get("AGNES_BASE", "https://apihub.agnes-ai.com/v1")
# 多账号并行：AGNES_API_KEY/AGNES_BASE 为 0 号，AGNES_API_KEY_2/AGNES_BASE_2 … 依次追加
ACCOUNTS = [(BASE, ENV.get("AGNES_API_KEY"))]
for _i in range(2, 40):
    if ENV.get(f"AGNES_API_KEY_{_i}"):
        ACCOUNTS.append((ENV.get(f"AGNES_BASE_{_i}", BASE).rstrip("/").removesuffix("/videos"), ENV[f"AGNES_API_KEY_{_i}"]))
IMAGE_MODEL = ENV.get("AGNES_IMAGE_MODEL", "agnes-image-2.5-flash")
VIDEO_MODEL = ENV.get("AGNES_VIDEO_MODEL", "agnes-video-2.5")
ALL_VIDEO_MODELS = ["agnes-video-2.5", "agnes-video-2.5-flash"]


class AgnesError(RuntimeError):
    pass


# 只有提交视频（POST /videos）限流：每个账号两次提交至少间隔 MIN_INTERVAL 秒（约 90s 一条）。
# 查询任务、图片、模型列表不受限，不走闸门。闸门跨进程共享（/run/lock 下每个 key 一个时间戳文件 + flock），
# 所以可以同时跑多个 build_ai 生成进程（小课镜头少，单进程时大部分账号空闲）。
import threading as _th, fcntl as _fcntl
MIN_INTERVAL = float(ENV.get("AGNES_MIN_INTERVAL", "90"))
# 夜间（默认 0–6 点）不限流：提交间隔缩到 AGNES_NIGHT_INTERVAL 秒，每个 key 并发 AGNES_NIGHT_WORKERS 个任务。
DAY_WORKERS = int(ENV.get("AGNES_WORKERS", "2"))
NIGHT_WORKERS = int(ENV.get("AGNES_NIGHT_WORKERS", "8"))
NIGHT_INTERVAL = float(ENV.get("AGNES_NIGHT_INTERVAL", "10"))
NIGHT_HOURS = tuple(int(x) for x in ENV.get("AGNES_NIGHT_HOURS", "0-6").split("-"))


def is_night():
    h = time.localtime().tm_hour
    return NIGHT_HOURS[0] <= h < NIGHT_HOURS[1]


def _live(key, default):
    """夜间参数每次现读 .env：改了数值，已在跑的进程到点也按新值走。"""
    try:
        return type(default)(_env().get(key, default))
    except ValueError:
        return default


def cur_interval():
    return _live("AGNES_NIGHT_INTERVAL", NIGHT_INTERVAL) if is_night() else MIN_INTERVAL


def cur_workers():
    return _live("AGNES_NIGHT_WORKERS", NIGHT_WORKERS) if is_night() else DAY_WORKERS


# 优先任务（如插队的知识点视频）：环境变量 AGNES_PRIORITY=1 的进程在 /run/lock 写 agnes_prio_<pid>，
# 存活期间其他进程不再占新槽（已占的做完才放），优先进程独享全部账号。
import glob as _glob
import atexit as _atexit
PRIORITY = os.environ.get("AGNES_PRIORITY") == "1"
if PRIORITY:
    _pf = f"/run/lock/agnes_prio_{os.getpid()}"
    open(_pf, "w").close()
    _atexit.register(lambda: os.path.exists(_pf) and os.remove(_pf))


def _prio_busy():
    for f in _glob.glob("/run/lock/agnes_prio_*"):
        try:
            os.kill(int(f.rsplit("_", 1)[1]), 0)
            return True
        except (ProcessLookupError, ValueError):
            try:
                os.remove(f)
            except OSError:
                pass
        except PermissionError:
            return True
    return False


class slot:
    """视频任务并发槽（跨进程）：每个 key 有 cur_workers() 个槽文件，flock 占住一个才提交/轮询。
    优先空闲最多的账号；全满时每 5 秒重试（白天→夜间槽位自动变多，夜间→白天已占的槽做完才释放）。"""
    _rr = [0]

    def __enter__(self):
        while True:
            if not PRIORITY and _prio_busy():
                time.sleep(15)
                continue
            n, lim = len(ACCOUNTS), cur_workers()
            start = slot._rr[0]
            slot._rr[0] += 1
            for k in range(n):
                acct = (start + k) % n
                kh = hashlib.md5(ACCOUNTS[acct][1].encode()).hexdigest()[:12]
                for i in range(lim):
                    f = open(f"/run/lock/agnes_slot_{kh}_{i}", "a+")
                    try:
                        _fcntl.flock(f, _fcntl.LOCK_EX | _fcntl.LOCK_NB)
                        self.f, self.acct = f, acct
                        return acct
                    except BlockingIOError:
                        f.close()
            time.sleep(5)

    def __exit__(self, *a):
        _fcntl.flock(self.f, _fcntl.LOCK_UN)
        self.f.close()


_GATE = {}
_GATE_LOCK = _th.Lock()


def _wait_turn(acct):
    with _GATE_LOCK:
        g = _GATE.setdefault(acct, _th.Lock())
    key = hashlib.md5(ACCOUNTS[acct][1].encode()).hexdigest()[:12]
    with g, open(f"/run/lock/agnes_gate_{key}", "a+") as f:
        _fcntl.flock(f, _fcntl.LOCK_EX)  # 跨进程：同一个 key 同一时刻只有一个提交者在等/提交
        f.seek(0)
        try:
            last = float(f.read().strip() or 0)
        except ValueError:
            last = 0.0
        wait = last + cur_interval() - time.time()
        if wait > 0:
            time.sleep(wait)
        f.seek(0); f.truncate(); f.write(str(time.time())); f.flush()
        _fcntl.flock(f, _fcntl.LOCK_UN)


def _req(method, path, body=None, timeout=300, acct=0):
    base, key = ACCOUNTS[acct]
    if method == "POST" and path == "/videos":
        _wait_turn(acct)
    if not key:
        raise AgnesError("缺少 AGNES_API_KEY（写在仓库根目录 .env）")
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(base + path, data=data, method=method,
                               headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        txt = e.read().decode("utf-8", "replace")
        raise AgnesError(f"HTTP {e.code} {path}: {txt[:400]}")


def _download(url, path, retries=6):
    tmp = path + ".part"
    for i in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=300) as resp, open(tmp, "wb") as f:
                f.write(resp.read())
            break
        except Exception as e:  # 断连/超时：退避重试
            if i == retries - 1:
                raise
            print(f"  下载失败重试 {i+1}: {e}", flush=True)
            time.sleep(10 * (i + 1))
    os.replace(tmp, path)


def _key(obj):
    return hashlib.md5(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def image(prompt, out_dir, size="720x1280", tag="img", regen=False, extra=None, acct=0):
    """文生图。返回 (本地路径, 远程 url)。"""
    body = {"model": IMAGE_MODEL, "prompt": prompt, "size": size, "n": 1, **(extra or {})}
    h = _key(body)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{tag}_{h}.png")
    meta = path + ".json"
    if os.path.exists(path) and os.path.exists(meta) and not regen:
        return path, json.load(open(meta))["url"]
    # 同一张图可能被并行的几集同时请求（kpmath 同单元各集共用课桌首帧图）：加文件锁，后到的等先到的生成完直接复用，
    # 否则两次生成互相覆盖，先用旧图提交的配音镜头在合成时 hash 对不上而全部重做（2026-12-10 三下 01 单元 ep3）。
    import fcntl
    lk = open(path + ".lock", "w")
    fcntl.flock(lk, fcntl.LOCK_EX)
    try:
        if os.path.exists(path) and os.path.exists(meta) and not regen:
            return path, json.load(open(meta))["url"]
        return _image_gen(body, path, meta, tag, acct)
    finally:
        fcntl.flock(lk, fcntl.LOCK_UN); lk.close()


def _image_gen(body, path, meta, tag, acct):
    for attempt in range(12):
        try:
            res = _req("POST", "/images/generations", body, acct=acct)
            url = res["data"][0]["url"]
            _download(url, path)
            json.dump({"url": url, "body": body, "task_id": res.get("task_id")}, open(meta, "w"),
                      ensure_ascii=False, indent=1)
            return path, url
        except (AgnesError, KeyError, urllib.error.URLError, TimeoutError, OSError) as e:
            if "quota" in str(e):
                raise
            if "无法生成该内容" in str(e) and attempt >= 3:  # 内容审核拒绝：结果有随机性（同一提示词时过时不过），试 4 次再放弃
                raise AgnesError("内容审核拒绝: " + tag)
            wait = 30 * (attempt + 1) if "429" in str(e) else 5
            print(f"  图片重试 {attempt + 1}（等 {wait}s）[{tag}]: {str(e)[:80]}")
            time.sleep(wait)
    raise AgnesError("图片生成失败: " + tag)


def video_submit(prompt, image_url=None, duration=5, extra=None, acct=0):
    """POST /videos（查询 GET /videos/{id}）。实测字段：mode=keyframe(首帧/尾帧图生视频)|reference(参考图 images)|text；
    seconds 是 4–12 的数字字符串；size 只有 "720P"；aspect_ratio 21:9/16:9/4:3/1:1/3:4/9:16。"""
    body = {"model": VIDEO_MODEL, "prompt": prompt, "seconds": str(int(min(max(duration, 4), 12))),
            "size": "720P", "aspect_ratio": "9:16", **(extra or {})}
    if image_url:
        body["mode"] = "keyframe"
        body["first_frame"] = image_url
        # 2026-11-26 起接口拒绝 keyframe + aspect_ratio（宽高比跟随首帧图，首帧本来就是 720x1280 竖图）
        body.pop("aspect_ratio", None)
    else:
        body["mode"] = "text"
    res = _req("POST", "/videos", body, acct=acct)
    tid = res.get("task_id") or res.get("id") or (res.get("data") or {}).get("task_id") \
        or (res.get("data") or {}).get("id")
    if not tid:
        raise AgnesError("提交视频任务没有返回 task_id: " + json.dumps(res, ensure_ascii=False)[:400])
    return tid, body


def _find_url(obj):
    """在任意嵌套结构里找第一个视频 url。"""
    if isinstance(obj, str):
        return obj if obj.startswith("http") and (".mp4" in obj or "video" in obj) else None
    if isinstance(obj, dict):
        for k in ("url", "video_url", "output", "result_url", "fail_reason"):
            if k in obj:
                u = _find_url(obj[k])
                if u:
                    return u
        for v in obj.values():
            u = _find_url(v)
            if u:
                return u
    if isinstance(obj, list):
        for v in obj:
            u = _find_url(v)
            if u:
                return u
    return None


def _status(res):
    d = res.get("data") if isinstance(res.get("data"), dict) else res
    return str(d.get("status") or d.get("task_status") or res.get("status") or "").lower()


def video_poll(tid, timeout=1800, acct=0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            res = _req("GET", f"/videos/{tid}", acct=acct)
        except AgnesError as e:
            if "429" in str(e) or "rate" in str(e):
                print(f"  … 查询被限流（账号 {acct}），60s 后再查", time.strftime("%H:%M"), flush=True)
                time.sleep(60)
                continue
            raise
        st = _status(res)
        if st in ("succeeded", "success", "completed", "succeed", "done"):
            url = _find_url(res)
            if not url:
                raise AgnesError("任务成功但没找到视频地址: " + json.dumps(res, ensure_ascii=False)[:500])
            return url, res
        if st in ("failed", "failure", "error", "cancelled"):
            raise AgnesError(f"视频任务失败 {tid}: " + json.dumps(res, ensure_ascii=False)[:500])
        time.sleep(20)
    raise AgnesError(f"视频任务超时 {tid}")


def video(prompt, out_dir, image_url=None, duration=5, tag="vid", regen=False, extra=None, acct=0):
    """图生视频 / 文生视频（同步等待）。返回本地 mp4 路径。"""
    os.makedirs(out_dir, exist_ok=True)
    if not regen:
        # 任何模型已经生成（或已提交）的同一镜头都直接复用，不重复扣费
        for m in [VIDEO_MODEL] + [x for x in ALL_VIDEO_MODELS if x != VIDEO_MODEL]:
            h = _key({"p": prompt, "i": image_url, "d": duration, "m": m, "x": extra or {}})
            path = os.path.join(out_dir, f"{tag}_{h}.mp4")
            if os.path.exists(path):
                return path
            if os.path.exists(path + ".json") and json.load(open(path + ".json")).get("task_id"):
                break
        else:
            h = _key({"p": prompt, "i": image_url, "d": duration, "m": VIDEO_MODEL, "x": extra or {}})
            path = os.path.join(out_dir, f"{tag}_{h}.mp4")
    else:
        h = _key({"p": prompt, "i": image_url, "d": duration, "m": VIDEO_MODEL, "x": extra or {}})
        path = os.path.join(out_dir, f"{tag}_{h}.mp4")
    meta = path + ".json"
    # 断点续跑：已提交但未下载的任务
    tid = None
    if os.path.exists(meta) and not regen:
        mm = json.load(open(meta))
        tid = mm.get("task_id")
        # 任务在哪个账号提交的就在哪个账号查询
        # 按 key 前缀找回提交任务的账号（同一平台可能有多个 key）
        keys = [k[:12] for _, k in ACCOUNTS]
        if mm.get("key") in keys:
            acct = keys.index(mm["key"])
        else:
            acct = None
            for i in range(len(ACCOUNTS)):
                if ACCOUNTS[i][0] != mm.get("base", ACCOUNTS[i][0]):
                    continue
                try:
                    _req("GET", f"/videos/{tid}", acct=i)
                    acct = i
                    break
                except AgnesError:
                    continue
            if acct is None:
                acct = 0
    resumed = bool(tid)
    if not tid:
        tid, body = video_submit(prompt, image_url, duration, extra, acct=acct)
        json.dump({"task_id": tid, "body": body, "base": ACCOUNTS[acct][0], "key": ACCOUNTS[acct][1][:12]}, open(meta, "w"),
                  ensure_ascii=False, indent=1)
        print(f"  [{tag}] 已提交 {tid}（账号 {acct}）")
    try:
        url, res = video_poll(tid, acct=acct)
    except AgnesError as e:
        if "视频任务失败" not in str(e):
            raise
        # 失败的任务不能留在 meta 里，否则以后每次续跑都读到同一个失败结果（upload_failed 等，2026-12-07）
        os.remove(meta)
        if not resumed:
            raise
        print(f"  [{tag}] 旧任务 {tid} 已失败，重新提交", flush=True)
        tid, body = video_submit(prompt, image_url, duration, extra, acct=acct)
        json.dump({"task_id": tid, "body": body, "base": ACCOUNTS[acct][0], "key": ACCOUNTS[acct][1][:12]}, open(meta, "w"),
                  ensure_ascii=False, indent=1)
        print(f"  [{tag}] 已提交 {tid}（账号 {acct}）")
        try:
            url, res = video_poll(tid, acct=acct)
        except AgnesError as e2:
            if "视频任务失败" in str(e2) and os.path.exists(meta):
                os.remove(meta)
            raise
    _download(url, path)
    m = json.load(open(meta))
    m.update({"url": url, "result": res})
    json.dump(m, open(meta, "w"), ensure_ascii=False, indent=1)
    print(f"  [{tag}] ✔ {path}")
    return path
