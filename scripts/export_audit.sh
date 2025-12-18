#!/usr/bin/env bash
grep "AUDIT" logs/openwebui/audit.log \
  | jq -r '.timestamp, .user, .collections, .query'
