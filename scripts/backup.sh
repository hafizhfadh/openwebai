#!/usr/bin/env bash
tar czf backups/milvus_$(date +%F).tar.gz volumes/milvus_data
tar czf backups/minio_$(date +%F).tar.gz volumes/minio_data
tar czf backups/logs_$(date +%F).tar.gz logs/
