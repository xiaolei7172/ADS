#!/usr/bin/env bash
# 单提交快照发布器：把 master 上唯一的根提交改写（amend）后强制推送。
#
# 为什么需要它：仓库压平后 master 恒为 1 个无父提交。每天/每周的产物更新
# 不能新增提交（否则历史又会长回来），只能改写这唯一提交。
#
# 用法: bash publish.sh <update|probe> <commit-message> <github-output-path>
#   update : git add --all（日更，拥有全部产物）
#   probe  : git add 仅 dead.txt + probe-snapshot.txt（死规则探测）
#
# 关键保护：
#   1. force-with-lease 带显式期望 SHA——并发时后推者不会覆盖先推者；
#   2. 被拒后 fetch 远端，用「本次产物补丁」重新应用到最新远端再推；
#   3. 若远端已含等价产物则跳过，不产生无意义的新快照；
#   4. 若 HEAD 有父提交（不是单提交快照）则拒绝改写，避免误伤未来历史。
set -eu

MODE="${1:-}"
MSG="${2:-}"
OUT="${3:-}"

case "$MODE" in
  update|probe) ;;
  *) echo "::error::用法: publish.sh <update|probe> <message> <output>" >&2; exit 2 ;;
esac
[ -n "$MSG" ] || { echo "::error::缺少提交信息" >&2; exit 2; }

git config user.email "action@github.com"
git config user.name "GitHub Action"

if [ "$MODE" = "update" ]; then
  git add --all
else
  git add -- data/mod/dead.txt data/mod/probe-snapshot.txt
fi

if git diff --cached --quiet; then
  [ -n "$OUT" ] && echo "changed=false" >> "$OUT"
  echo "⏭️ 无变化，master 保持当前单提交快照"
  exit 0
fi

# HEAD 必须是根提交。压平后恒满足；若哪天不满足，宁可报错也不改写历史。
# 用 cat-file 查 'parent' 行而非 rev-parse HEAD^（后者在根提交会原样回显 "HEAD^"）。
if git cat-file -p HEAD | grep -q '^parent '; then
  echo "::error::master 不是单提交快照（HEAD 有父提交），拒绝 amend" >&2
  exit 1
fi

BASE="$(git rev-parse HEAD)"
git commit --amend -m "$MSG"
OURS="$(git rev-parse HEAD)"
PATCH="$(mktemp)"
git diff --binary "$BASE" "$OURS" > "$PATCH"

branch="${GITHUB_REF_NAME:-master}"
expect="$BASE"
i=1
while [ "$i" -le 3 ]; do
  echo "▶ 发布尝试 $i/3（期望远端 ${expect:0:8}）"
  if git push --force-with-lease="refs/heads/$branch:$expect" origin "HEAD:refs/heads/$branch"; then
    [ -n "$OUT" ] && echo "changed=true" >> "$OUT"
    echo "✅ 已发布单提交快照 ${OURS:0:8}"
    rm -f "$PATCH"
    exit 0
  fi

  echo "⚠️ 推送被拒（远端已移动），fetch 后重新应用本次改动"
  git fetch --quiet origin "$branch"
  REMOTE="$(git rev-parse FETCH_HEAD)"
  expect="$REMOTE"
  git reset --hard -q FETCH_HEAD

  # 远端刚被同类实例发布（排队重复实例 / 并发同类运行）→ 直接认账跳过。
  # 产物体里含时间戳（README 更新时间、趋势图等），逐字节反向补丁必然对不上，
  # 2026-12-16 run 509 因此被误判「远端改动与本次产物冲突」并误开失败 issue。
  # 提交主题是同类流程自己写的，用它判断"远端已有等价的本次产物"最稳妥。
  REMOTE_MSG="$(git log -1 --format=%s FETCH_HEAD)"
  case "$MODE" in
    update) SAME_PREFIX='✅ 规则自动更新 ' ;;
    probe)  SAME_PREFIX='☠️ 死规则清单更新 ' ;;
  esac
  case "$REMOTE_MSG" in
    "$SAME_PREFIX"*)
      echo "⏭️ 远端已由同类实例发布（${REMOTE:0:8}：$REMOTE_MSG），本次跳过"
      [ -n "$OUT" ] && echo "changed=false" >> "$OUT"
      rm -f "$PATCH"
      exit 0
      ;;
  esac

  # 远端已含等价产物（逐字节相同、补丁可反向撤销）→ 跳过
  if git apply --reverse --check "$PATCH" 2>/dev/null; then
    echo "⏭️ 远端已含等价产物，本次跳过"
    [ -n "$OUT" ] && echo "changed=false" >> "$OUT"
    rm -f "$PATCH"
    exit 0
  fi
  # 远端改了同一批文件且与本次冲突 → 交人工，绝不静默覆盖
  if ! git apply --check "$PATCH" 2>/dev/null; then
    echo "::error::远端改动与本次产物冲突，需人工介入" >&2
    rm -f "$PATCH"
    exit 1
  fi
  git apply "$PATCH"
  git add --all
  git commit --amend -m "$MSG"
  OURS="$(git rev-parse HEAD)"
  i=$((i+1))
done

echo "::error::3 次推送均失败，产物未发布" >&2
rm -f "$PATCH"
exit 1
