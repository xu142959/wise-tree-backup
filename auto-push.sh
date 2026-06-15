#!/bin/bash
# sync-and-push.sh — 每天01:07 cron调用: 同步产出到wise-tree-repo + push
set -e

SRC="$HOME/AutoGPT"
DST="$HOME/wise-tree-repo"
USER="xu142959"
REPO="wise-tree-backup"

echo "📦 同步产出到 git 仓库..."

# 只同步我自己的产出 (不碰 upstream classic/)
for item in .my_brain wise-tree products CLAUDE.md AGENTS.md README.md; do
  if [ -e "$SRC/$item" ]; then
    rsync -a --delete "$SRC/$item" "$DST/$item" 2>/dev/null || \
    cp -R "$SRC/$item" "$DST/$item" 2>/dev/null
    echo "  ✓ $item"
  fi
done

cd "$DST"

# 跳过没变化的情况
if git diff --quiet && git diff --cached --quiet 2>/dev/null; then
  echo "📬 无变更, 跳过 push"
  exit 0
fi

DATE=$(date "+%Y-%m-%d %H:%M")
git add -A
git commit -m "auto-backup $DATE" --allow-empty 2>/dev/null || true

# push — SSH agent已由cron会话持有
GIT_SSH_COMMAND="ssh -o AddKeysToAgent=no" git push origin main 2>&1
echo "✅ 已推送到 https://github.com/$USER/$REPO"