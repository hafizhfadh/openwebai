PROJECT=llm-platform
COMPOSE=docker compose
ENV_FILE=.env

.PHONY: help up down restart logs ps clean pull init-minio ingest

help:
	@echo "Available targets:"
	@echo "  make up           - Start all services"
	@echo "  make down         - Stop all services"
	@echo "  make restart      - Restart stack"
	@echo "  make logs         - Tail logs"
	@echo "  make ps           - Show containers"
	@echo "  make pull         - Pull images"
	@echo "  make clean        - Remove volumes"
	@echo "  make init-minio   - Create MinIO bucket"
	@echo "  make ingest       - Run local ingestion"

up:
	$(COMPOSE) --env-file $(ENV_FILE) up -d

down:
	$(COMPOSE) down

restart:
	$(COMPOSE) down
	$(COMPOSE) --env-file $(ENV_FILE) up -d

logs:
	$(COMPOSE) logs -f

ps:
	$(COMPOSE) ps

pull:
	$(COMPOSE) pull

clean:
	$(COMPOSE) down -v

init-minio:
	docker exec -it milvus-minio sh -c "\
		mc alias set local http://localhost:9000 $$MINIO_ROOT_USER $$MINIO_ROOT_PASSWORD && \
		mc mb -p local/$$MINIO_BUCKET || true"

ingest:
	python3 ingestion/scripts/ingest_local.py \
		--source data/knowledge \
		--milvus $$MILVUS_URI

sync-gdrive:
	./sync/rclone/sync.sh gdrive CompanyPolicies data/staging/incoming/compliance

sync-onedrive:
	./sync/rclone/sync.sh onedrive Compliance data/staging/incoming/compliance

sync-s3:
	./sync/rclone/sync.sh s3 company-knowledge/compliance data/staging/incoming/compliance

ingest-cloud:
	python ingestion/scripts/ingest_local.py \
		--source data/staging/validated \
		--milvus $$MILVUS_URI \
		--collection compliance_cloud

classify:
	python ingestion/scripts/classify_and_validate.py

ingest-safe:
	make classify
	python ingestion/scripts/ingest_local.py \
		--source data/staging/validated \
		--milvus $$MILVUS_URI \
		--collection compliance_safe \
		--drop

export-logs:
	./scripts/export_openwebui_logs.sh
