#!/usr/bin/env bash
set -euo pipefail

SOURCE_NAME="$1"      # gdrive | onedrive | s3
REMOTE_PATH="$2"      # remote folder
TARGET_DIR="$3"       # local target

if [[ -z "$SOURCE_NAME" || -z "$REMOTE_PATH" || -z "$TARGET_DIR" ]]; then
  echo "Usage: sync.sh <source> <remote_path> <local_target>"
  exit 1
fi

mkdir -p "$TARGET_DIR"

echo "[SYNC] $SOURCE_NAME:$REMOTE_PATH → $TARGET_DIR"

rclone sync \
  "$SOURCE_NAME:$REMOTE_PATH" \
  "$TARGET_DIR" \
  --checksum \
  --copy-links \
  --exclude "*.tmp" \
  --exclude "*.bak"

echo "[OK] Sync complete"
