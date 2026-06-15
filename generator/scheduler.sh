#!/bin/bash
# 🗞️ 蜂巢日报 · 调度器
# cron: 30 7,19 * * *
# 包装 publish_newspaper.sh，供 crontab 调用

EDITION="${1:-morning}"
SCRIPT_DIR="$HOME/.openclaw/workspace/projects/video-pipeline"
LOG_DIR="$HOME/Desktop/每日报纸/logs"

mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/$(date +%Y-%m-%d)-${EDITION}.log"

exec > "$LOG_FILE" 2>&1

echo "[$(date '+%H:%M:%S')] 🗞️ 蜂巢日报 ${EDITION} 开始"
bash "$SCRIPT_DIR/publish_newspaper.sh" "$EDITION"
RC=$?
echo "[$(date '+%H:%M:%S')] 🗞️ 完成 (exit=$RC)"
exit $RC
