#!/usr/bin/env bash
# 把 lessons/<学科>/<册>/<课>/.cache 里的中间产物（gen 镜头、tts、ai_build、联系表、mix.wav、日志…）
# 打包推到 NAS，sha256 校验一致后删除本地文件。由 systemd push-cache.timer 每 30 分钟调用。
#
# 一课什么时候推：它的成片已经被 push_nas.sh 推走（output/.pushed.tsv 里有记录、output/ 里没有本地副本），
#   且 .cache 里所有文件的 mtime 都早于成片推送时间、早于 PUSH_CACHE_MIN_AGE 分钟（默认 60），且没有进程在处理这课。
#   重做一课时新生成的文件 mtime 较新，等新成片推走后才会再推（只推新增文件，已在 NAS 的直接删）。
# NAS 上的位置：$NAS_DIR/中间产物/<学科>/<册>/<课>/<时间>_<gen|tts|ai_build|misc>.tar.zst（只增不覆盖）
# 本地记录：<课>/.cache/.nas/manifest.tsv（路径 / 字节 / mtime / 所在包），.cache/.nas/offloaded 表示本地已删。
#   有 offloaded 时 build.build_timing 会拒绝运行（否则会重新花钱生成）；先用 engine/pull_cache.sh <课目录> 拉回。
#
#   engine/push_cache.sh                 推所有满足条件的课
#   engine/push_cache.sh --dry-run       只列出会处理的课和文件数
#   engine/push_cache.sh --keep          推送 + 校验，不删本地
#   engine/push_cache.sh <课目录>…       只处理这些课（仍然要求成片已推送）
# 日志：/root/data/disk/logs/push_cache.log
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REMOTE_HOST="${NAS_HOST:-nas}"
REMOTE_BASE="${NAS_DIR:-/volume1/教学视频}/中间产物"
MIN_AGE_MIN="${PUSH_CACHE_MIN_AGE:-60}"
LEDGER="$ROOT/output/.pushed.tsv"
LOG_DIR=/root/data/disk/logs
LOCK=/run/lock/push_cache.lock
SSH_OPTS=(-o BatchMode=yes -o ConnectTimeout=20 -o ServerAliveInterval=30 -o ServerAliveCountMax=6
          -o ControlMaster=auto -o "ControlPath=/run/lock/push_cache_ssh_%C" -o ControlPersist=120)

DRY=0; KEEP=0; ONLY=()
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    --keep) KEEP=1 ;;
    -*) echo "unknown arg: $a" >&2; exit 2 ;;
    *) ONLY+=("$(cd "$a" && pwd)") || exit 2 ;;
  esac
done

mkdir -p "$LOG_DIR"
log() { echo "$(date '+%F %T') $*" | tee -a "$LOG_DIR/push_cache.log"; }
rssh() { ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "$@"; }

exec 9>"$LOCK"
flock -n 9 || { echo "another push_cache is running"; exit 0; }

TMP=$(mktemp -d /root/data/disk/tmp/push_cache.XXXXXX) || exit 1
trap 'rm -rf "$TMP"' EXIT

# 成片最近一次推送时间（epoch）：ledger 第 2 列是 output/ 下的相对路径，如 语文/五年级下册/20-金字塔_竖屏.mp4
pushed_epoch() {
  local t
  t=$(awk -F'\t' -v p="$1_" 'index($2, p) == 1 && $2 ~ /\.mp4$/ {t = $1} END {print t}' "$LEDGER")
  [ -n "$t" ] && date -d "$t" +%s
}

# 有别的进程命令行里带着这课的路径（build_ai / gen_multi / pipeline 等），本脚本自己除外
busy() {
  local p
  for p in $(pgrep -f -- "$1"); do
    grep -qa push_cache /proc/"$p"/cmdline 2>/dev/null || return 0
  done
  return 1
}

# <课>/.cache/.hold*（24 小时内建的）= 排队等重做，暂不推走（2026-12-04：拉回后还在排队的课又被推走）
held() {
  [ -n "$(find "$1" -maxdepth 1 -name '.hold*' -mmin -1440 2>/dev/null | head -1)" ]
}

# 推一组文件（$1 组名，$2 NUL 分隔的文件列表，路径相对 .cache）；成功后把它们记进 manifest 并删除
push_group() {
  local cache="$1" rel="$2" group="$3" list="$4" stamp="$5"
  local name="${stamp}_${group}.tar.zst"
  local rdir="$REMOTE_BASE/$rel" qd qf lsum rsum
  qd=$(printf '%q' "$rdir"); qf=$(printf '%q' "$rdir/$name")
  local n bytes
  n=$(tr -cd '\0' < "$list" | wc -c)
  bytes=$(cd "$cache" && xargs -0 stat -L -c %s < "$list" | awk '{s+=$1} END {print s+0}')
  log "  $rel $group：$n 个文件 $((bytes / 1048576))MB → $name"
  # 边打包边上传，不落本地临时包（系统盘、数据盘都紧张）
  rm -f "$TMP/fifo" "$TMP/sha"; mkfifo "$TMP/fifo"
  sha256sum < "$TMP/fifo" | cut -c1-64 > "$TMP/sha" &
  local shapid=$!
  tar -cf - -C "$cache" -h --no-recursion --null -T "$list" \
    | zstd -1 -T1 -q \
    | tee "$TMP/fifo" \
    | rssh "mkdir -p $qd && cat > $qf.part && mv -f $qf.part $qf"
  local st=("${PIPESTATUS[@]}")
  wait "$shapid"
  lsum=$(cat "$TMP/sha" 2>/dev/null)
  if [ "${st[0]}" != 0 ] || [ "${st[1]}" != 0 ] || [ "${st[3]}" != 0 ]; then
    log "  WARN $rel $group 打包/传输失败（tar=${st[0]} zstd=${st[1]} ssh=${st[3]}），本地保留"
    rssh "rm -f $qf.part $qf" >/dev/null 2>&1
    return 1
  fi
  rsum=$(rssh "sha256sum -- $qf" | cut -c1-64)
  if [ ${#lsum} -ne 64 ] || [ "$lsum" != "$rsum" ]; then
    log "  MISMATCH $rel $group（本地 ${lsum:0:12} / NAS ${rsum:-无}），本地保留"
    rssh "rm -f $qf" >/dev/null 2>&1
    return 1
  fi
  # 记 manifest；打包后又被改过的文件不删、不记（下次再推）
  # 上传可能要一两个小时，期间这课可能被重新合成：删前再查一次（2026-12-04 景阳冈合成中途 tts 被删）
  if busy "$rel" || held "$cache"; then
    log "  $rel $group 已推到 NAS，但这课正在处理/被保留，本地不删"
    return 0
  fi
  [ "$KEEP" = 0 ] && date '+%F %T' > "$cache/.nas/offloaded"   # 先打标记再删
  # 当前状态与打包前清单一致的才记录、删除
  (cd "$cache" && xargs -0 -r stat -L -c $'%n\t%s\t%Y' -- < "$list" 2>/dev/null) > "$TMP/now"
  awk -F'\t' -v N="$name" 'FILENAME == ARGV[1] {ok[$0] = 1; next} ($0 in ok) {print $0 "\t" N}' \
    "$TMP/listed" "$TMP/now" > "$TMP/done"
  cat "$TMP/done" >> "$cache/.nas/manifest.tsv"
  if [ "$KEEP" = 0 ]; then
    cut -f1 "$TMP/done" | tr '\n' '\0' | (cd "$cache" && xargs -0 -r rm -f --)
  fi
  log "  ✔ $rel $group sha ${lsum:0:12}"
  return 0
}

process_lesson() {
  local L="$1"
  local cache="$L/.cache"
  local rel="${L#"$ROOT/lessons/"}"
  [ -d "$cache" ] || return 0

  # 文件清单：路径 / 字节 / mtime（-L 跟随 gen、ai_build 指向数据盘的软链接）
  (cd "$cache" && find -L . -type f -not -path './.nas/*' -not -name '*.part' -not -name '*.lock' \
      -printf '%P\t%s\t%Ts\n') > "$TMP/files"
  [ -s "$TMP/files" ] || return 0

  local pe now maxc
  pe=$(pushed_epoch "$rel") || pe=""
  if [ -z "$pe" ]; then return 0; fi                                    # 成片还没推过
  compgen -G "$ROOT/output/${rel}_*.mp4" >/dev/null && return 0         # 有新成片待推
  maxc=$(awk -F'\t' '$3 > m {m = $3} END {print m + 0}' "$TMP/files")
  now=$(date +%s)
  [ "$maxc" -ge "$pe" ] && return 0                                     # 成片推送后又有改动（在重做）
  [ $((now - maxc)) -lt $((MIN_AGE_MIN * 60)) ] && return 0
  busy "$rel" && return 0                                               # 有进程在处理这课
  held "$cache" && return 0                                             # 排队等重做

  local mf="$cache/.nas/manifest.tsv"
  if [ "$DRY" = 1 ]; then [ -f "$mf" ] || mf=/dev/null
  else mkdir -p "$cache/.nas"; touch "$mf"; fi
  cp "$TMP/files" "$TMP/listed"
  rm -f "$TMP"/known "$TMP"/list_*

  # 已在 NAS 上的（之前推过、后来 pull 回来的）直接删；其余按子目录分组上传
  local known g
  awk -F'\t' -v T="$TMP" '
    FILENAME == ARGV[1] {seen[$1 FS $2 FS $3] = 1; next}
    { k = $1 FS $2 FS $3
      if (k in seen) g = "known"
      else if ($1 ~ /^gen\//) g = "list_gen"
      else if ($1 ~ /^tts\//) g = "list_tts"
      else if ($1 ~ /^ai_build\//) g = "list_ai_build"
      else g = "list_misc"
      printf "%s%c", $1, 0 > (T "/" g) }
  ' "$mf" "$TMP/files"
  for g in known list_gen list_tts list_ai_build list_misc; do touch "$TMP/$g"; done
  known=$(tr -cd '\0' < "$TMP/known" | wc -c)

  if [ "$DRY" = 1 ]; then
    local s="$rel：已在 NAS $known"
    for g in gen tts ai_build misc; do s+=" $g $(tr -cd '\0' < "$TMP/list_$g" | wc -c)"; done
    echo "$s"; return 0
  fi

  local stamp ok=1
  stamp=$(date +%Y%m%d-%H%M%S)
  for g in gen tts ai_build misc; do
    [ -s "$TMP/list_$g" ] || continue
    push_group "$cache" "$rel" "$g" "$TMP/list_$g" "$stamp" || ok=0
  done
  if [ "$KEEP" = 0 ] && [ "$known" -gt 0 ]; then
    date '+%F %T' > "$cache/.nas/offloaded"
    (cd "$cache" && xargs -0 rm -f -- < "$TMP/known")
    log "  $rel 删除已在 NAS 的 $known 个文件"
  fi
  [ "$ok" = 1 ]
}

if [ ${#ONLY[@]} -gt 0 ]; then LESSONS=("${ONLY[@]}")
else mapfile -t LESSONS < <(find "$ROOT/lessons" -mindepth 4 -maxdepth 4 -type d -name .cache -printf '%h\n' | sort)
fi

if [ "$DRY" = 0 ] && ! rssh "mkdir -p $(printf '%q' "$REMOTE_BASE") && test -w $(printf '%q' "$REMOTE_BASE")"; then
  log "ERROR NAS 不可达或 $REMOTE_BASE 不可写，跳过"
  exit 1
fi

bad=0
for L in "${LESSONS[@]}"; do
  process_lesson "$L" || bad=$((bad + 1))
done
[ "$DRY" = 0 ] && [ "$bad" -gt 0 ] && log "本轮有 $bad 课未完全成功，下次重试"
[ "$bad" -eq 0 ]
