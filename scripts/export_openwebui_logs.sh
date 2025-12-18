#!/usr/bin/env bash
# Script to export OpenWebUI container logs to the logs directory

set -euo pipefail

LOG_DIR="logs/openwebui"
mkdir -p "$LOG_DIR"

# Export current logs
docker compose logs openwebui > "$LOG_DIR/openwebui-$(date +%Y%m%d-%H%M%S).log"

echo "Logs exported to $LOG_DIR/"
