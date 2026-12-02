#!/usr/bin/env bash
# 把 push_cache.sh 推到 NAS 的中间产物拉回本地（重做某课之前用）。
#   engine/pull_cache.sh lessons/语文/五年级下册/20-金字塔 [更多课目录…]
# 按时间顺序解开 NAS 上该课的所有 .tar.zst（后推的覆盖先推的），成功后删掉 .cache/.nas/offloaded。
# gen、ai_build 是指向数据盘的软链接，解包时沿用软链接，文件仍落在数据盘。
# NAS 上的包保留；以后再推这课时，没改过的文件按 manifest 直接删本地、不重复上传。
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REMOTE_HOST="${NAS_HOST:-nas}"
REMOTE_BASE="${NAS_DIR:-/volume1/教学视频}/中间产物"
SSH_OPTS=(-o BatchMode=yes -o ConnectTimeout=20 -o ServerAliveInterval=30 -o ServerAliveCountMax=6)
rssh() { ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "$@"; }

[ $# -gt 0 ] || { echo "用法：$0 <课目录>…" >&2; exit 2; }
bad=0
for a in "$@"; do
  L=$(cd "$a" && pwd) || { bad=$((bad + 1)); continue; }
  rel="${L#"$ROOT/lessons/"}"
  cache="$L/.cache"
  rdir="$REMOTE_BASE/$rel"
  mapfile -t packs < <(rssh "ls -1 $(printf '%q' "$rdir") 2>/dev/null" | grep '\.tar\.zst$' | sort)
  if [ ${#packs[@]} -eq 0 ]; then
    echo "$rel：NAS 上没有中间产物"; bad=$((bad + 1)); continue
  fi
  ok=1
  for p in "${packs[@]}"; do
    echo "$rel ← $p"
    rssh "cat $(printf '%q' "$rdir/$p")" | zstd -d -q | tar -xf - -C "$cache" --keep-directory-symlink
    st=("${PIPESTATUS[@]}")
    if [ "${st[0]}" != 0 ] || [ "${st[1]}" != 0 ] || [ "${st[2]}" != 0 ]; then
      echo "  失败（ssh=${st[0]} zstd=${st[1]} tar=${st[2]}）"; ok=0; break
    fi
  done
  if [ "$ok" = 1 ]; then rm -f "$cache/.nas/offloaded"; echo "  ✔ 已拉回"
  else bad=$((bad + 1)); fi
done
[ "$bad" -eq 0 ]
