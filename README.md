# Private Enterprise LLM Platform (RAG-Based)

## Overview

This project implements a **private, enterprise-grade LLM platform**
using **Retrieval-Augmented Generation (RAG)**.

The system is designed for **regulated environments** and ensures:
- No hallucinated answers
- No external data leakage
- Strict access control
- Full auditability
- Local inference only

The platform is suitable for financial institutions, regulated enterprises,
and internal knowledge systems.

---

## Core Principles

- Evidence-only answers
- Controlled data ingestion
- Role-based access
- Full audit logging
- Deterministic behavior
- DGX Spark AI ready

---

## Architecture Summary

- **UI & Orchestration**: OpenWebUI
- **Inference**: Ollama (CPU) → vLLM (GPU on DGX)
- **Embeddings**: sentence-transformers (CPU) → GPU embeddings
- **Vector DB**: Milvus
- **Object Storage**: MinIO
- **Auth**: OIDC / LDAP (Keycloak)
- **Ingestion**: Scripted, auditable pipeline

No external AI APIs are used.

---

## Project Structure

.
├── compose.yaml
├── .env
├── Makefile
├── README.md

├── data/
│ ├── knowledge/
│ ├── staging/
│ └── embeddings-cache/

├── ingestion/
│ ├── scripts/
│ ├── config/
│ └── requirements.txt

├── sync/
│ └── rclone/

├── datasets/
│ └── scripts/

├── logs/
├── backups/
├── security/
└── docs/
└── regulatory/


---

## Data Ingestion Workflow

1. Sync data from approved sources
2. Stage incoming documents
3. Classify and detect PII
4. Reject unsafe documents
5. Chunk and embed validated documents
6. Store vectors in Milvus

Only validated documents are searchable.

---

## Query Workflow

1. User authenticates via SSO
2. Query is restricted to assigned collection
3. Relevant documents are retrieved
4. LLM answers using retrieved text only
5. Sources are cited
6. Query is logged for audit

If no document is found, the system refuses to answer.

---

## Security & Compliance

- Centralized authentication (OIDC / LDAP)
- Collection-based access control
- No internet access during inference
- No training on company data
- Full query audit logs
- Backup & recovery procedures

### Designed to align with:
- OJK IT Risk Management
- Bank Indonesia system requirements
- ISO 27001 principles

---

## Development vs Production

| Environment | Inference | Embeddings |
|-------------|-----------|------------|
| Laptop / VM | Ollama    | CPU        |
| DGX Spark AI| vLLM      | GPU        |

Architecture and governance remain identical.

---

## Common Operations

```bash
make up              # Start platform
make down            # Stop platform
make ingest          # Ingest local data
make ingest-safe     # Ingest validated data only
make logs            # View logs
make clean           # Remove volumes
```

---

### What This System Is NOT

- Not a public chatbot
- Not an autonomous agent
- Not a model training pipeline
- Not connected to external AI services

---

### Intended Use

- Internal knowledge assistant
- Compliance & policy lookup
- Operational documentation search
- Controlled AI augmentation

---

### License & Usage 

Internal enterprise use only.
All data remains under company control.
