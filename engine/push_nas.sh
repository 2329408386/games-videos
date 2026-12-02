#!/usr/bin/env bash
# 把 output/ 里出好的成片推到家里 NAS（Tailscale，ssh 别名 nas），sha256 校验一致后删除本地。
#   engine/push_nas.sh            推送修改时间超过 5 分钟的文件
#   engine/push_nas.sh --dry-run  只列出将要推送的文件
#   engine/push_nas.sh --keep     推送 + 校验，但不删本地
# 只推某些子路径（: 分隔）：PUSH_ONLY='语文/二年级上册:语文/三年级上册' engine/push_nas.sh
# 排除（find -path 通配）：PUSH_EXCLUDE='*四年级*'（正在生成的册先不推）
#   timer 用的范围写在 /etc/systemd/system/push-nas.service 的 Environment=PUSH_ONLY=
# 记录：output/.pushed.tsv（时间 / 相对路径 / 字节数 / sha256）；日志：/root/data/disk/logs/push_nas.log
# 由 systemd timer push-nas.timer 每 10 分钟调用。
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/output"
REMOTE_HOST="${NAS_HOST:-nas}"
REMOTE_DIR="${NAS_DIR:-/volume1/教学视频}"
MIN_AGE_MIN="${PUSH_MIN_AGE:-5}"
LEDGER="$SRC/.pushed.tsv"
LOG_DIR=/root/data/disk/logs
LOCK=/run/lock/push_nas.lock
SSH_OPTS=(-o BatchMode=yes -o ConnectTimeout=20 -o ControlMaster=auto
          -o "ControlPath=/run/lock/push_nas_ssh_%C" -o ControlPersist=120)

DRY=0; KEEP=0
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    --keep) KEEP=1 ;;
    *) echo "unknown arg: $a" >&2; exit 2 ;;
  esac
done

mkdir -p "$LOG_DIR"
log() { echo "$(date '+%F %T') $*" | tee -a "$LOG_DIR/push_nas.log"; }

exec 9>"$LOCK"
flock -n 9 || { echo "another push is running"; exit 0; }

rssh() { ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "$@"; }

# 待推文件：普通文件、不以 . 开头、修改时间超过 MIN_AGE_MIN 分钟
# PUSH_ONLY 可写多个子路径，用 : 分隔（如 '语文/二年级上册:语文/三年级上册'），留空 = 全部
IFS=':' read -ra ONLY <<< "${PUSH_ONLY:-}"; [ ${#ONLY[@]} -eq 0 ] && ONLY=("")
FILES=()
for o in "${ONLY[@]}"; do
  mapfile -d '' -O "${#FILES[@]}" FILES < <(cd "$SRC" && find . -type f -not -path '*/.*' -path "./$o*" -not -path "${PUSH_EXCLUDE:-/nonexistent}" -mmin "+$MIN_AGE_MIN" -printf '%P\0' | sort -z)
done
[ "${#FILES[@]}" -eq 0 ] && exit 0

if [ "$DRY" = 1 ]; then
  printf '%s\n' "${FILES[@]}"; echo "共 ${#FILES[@]} 个文件"; exit 0
fi

if ! rssh "test -d '$REMOTE_DIR' && test -w '$REMOTE_DIR'"; then
  log "ERROR NAS 不可达或 $REMOTE_DIR 不可写，跳过（本地文件保留）"
  exit 1
fi

log "开始推送 ${#FILES[@]} 个文件"

# UGOS 改过的 rsync / sftp 不认 ssh 传来的路径，所以直接用 ssh 流式写入：
# 先写 .part 再 mv，NAS 上不会留下半截文件；新文件继承共享文件夹的 ACL。
ok=0; bad=0
for f in "${FILES[@]}"; do
  lsum=$(sha256sum -- "$SRC/$f" | cut -d' ' -f1)
  q=$(printf '%q' "$REMOTE_DIR/$f")
  qd=$(printf '%q' "$(dirname "$REMOTE_DIR/$f")")
  rsum=$(rssh "sha256sum -- $q 2>/dev/null" | cut -d' ' -f1)
  if [ "$rsum" != "$lsum" ]; then
    if ! rssh "mkdir -p $qd && cat > $q.part && mv -f $q.part $q" < "$SRC/$f"; then
      rssh "rm -f $q.part" >/dev/null 2>&1
      log "WARN 传输失败 $f"
    fi
    rsum=$(rssh "sha256sum -- $q 2>/dev/null" | cut -d' ' -f1)
  fi
  if [ -n "$rsum" ] && [ "$lsum" = "$rsum" ]; then
    size=$(stat -c %s -- "$SRC/$f")
    printf '%s\t%s\t%s\t%s\n' "$(date '+%F %T')" "$f" "$size" "$lsum" >> "$LEDGER"
    if [ "$KEEP" = 0 ]; then rm -f -- "$SRC/$f"; fi
    ok=$((ok+1))
  else
    log "MISMATCH $f（本地 ${lsum:0:12} / NAS ${rsum:-无}），保留本地，下次重试"
    bad=$((bad+1))
  fi
done

# 清理推空的子目录（output/ 本身保留）
[ "$KEEP" = 0 ] && find "$SRC" -mindepth 1 -type d -empty -not -path '*/.*' -delete

log "完成：成功 $ok，失败 $bad$([ "$KEEP" = 1 ] && echo '（--keep，本地未删）')"
[ $bad -eq 0 ]
