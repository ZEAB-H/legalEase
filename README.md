# LegalEase — AI Legal Document Analyzer

**Project**: LegalEase — Contract clause risk & compliance checker

**Goal**: Provide lawyers, legal ops, and contract managers a fast, accurate AI-powered tool that ingests contracts (PDF/DOCX), extracts clauses, flags risk/compliance issues, suggests remediation language, and produces audit-ready reports.

## Table of Contents

- [1. High-level Summary](#1-high-level-summary)
- [2. Tech Stack](#2-tech-stack)
- [3. Product Requirements](#3-product-requirements-document-prd)
- [4. System Architecture](#4-system-design--architecture)
- [5. API Design](#5-api-design-example-endpoints)
- [6. Data Models](#6-data-models-mongodb-documents)
- [7. Folder Structure](#7-folder-structure-monorepo-suggestion)
- [8. Implementation Roadmap](#8-implementation-roadmap--milestones)
- [9. Risks & Mitigations](#9-risks--mitigations)

## 1. High-level Summary

LegalEase analyzes legal contracts using an LLM + specialized NLP pipelines to:

- Extract clause-level structure
- Classify clause types (e.g., confidentiality, indemnity, limitation of liability)
- Score risk/compliance against configurable rule sets
- Provide recommended alternative clause language
- Produce exportable reports

It will be built as a web app (React) with an API server (Flask), an ML inference service (Hugging Face / transformers or HF Inference API), and MongoDB for document & metadata storage. Optional worker queue (Celery/RQ) handles heavy/documented processing, with S3-compatible storage for files.

## 2. Tech Stack

### Frontend

- React (Vite or Create React App)
- TypeScript
- Tailwind CSS (or Material UI for more component fidelity)
- React Query / SWR for data fetching
- PDF.js for previewing PDF files
- Draft.js / Slate / TipTap for editing extracted clause text
- Charting: Recharts or Chart.js for risk dashboards

### Backend

- Python Flask (Flask-RESTful or FastAPI if you prefer async/auto-docs)
- Gunicorn + Uvicorn (if FastAPI)
- Celery (Redis broker) or RQ + Redis for background jobs
- Pydantic for request/response validation (or Marshmallow)

### ML / Inference

- Hugging Face Transformers (fine-tuned model for clause classification + question-answering)
- Option A: HF Inference API (hosted) — faster to integrate, less ops
- Option B: Self-hosted inference with `transformers` + `accelerate` on GPU instances (for throughput control)
- Sentence-transformers for semantic search / similarity
- LangChain (optional) for orchestrating LLM calls and prompt templates

### Storage & Database

- MongoDB (primary document & metadata store)
- S3-compatible object storage (AWS S3, DigitalOcean Spaces, MinIO) for uploaded files
- Redis for caching and Celery broker

### Authentication & Authorization

- Auth: OAuth2 / OpenID Connect (Auth0, Keycloak, or NextAuth for React)
- Role-based access control (RBAC): admin, reviewer, viewer, auditor

### Observability & Infra

- Docker & Docker Compose (local dev)
- Kubernetes (EKS/GKE) for production (optional)
- Prometheus + Grafana for metrics
- Sentry for error tracking
- ELK / OpenSearch or CloudWatch for logs

### CI/CD

- GitHub Actions / GitLab CI for build/test/deploy pipelines
- Terraform or Pulumi for infra-as-code (optional)

### Other tools

- Pre-commit, Black / isort, ESLint
- OpenAPI / Swagger for API documentation

## 3. Product Requirements Document (PRD)

### 3.1 Objective

Deliver a secure, auditable web application that: ingests legal documents, extracts and classifies clauses, highlights risky clauses with severity scores and suggested remediations, and exports findings.

### 3.2 Target users

- General counsel / in-house counsel
- Contract managers / procurement
- Paralegals and compliance teams
- External law firms (paid tier)

### 3.3 Key features (MVP and roadmap)

**MVP (v1)**

1. User authentication & RBAC
2. Upload DOCX / PDF and store files in S3-compatible storage
3. Background processing pipeline: text extraction → clause segmentation → clause classification → risk scoring
4. Interactive UI: clause list, clause viewer, inline comments, suggested alternative language
5. Export: PDF/CSV report of clause-level risks + audit trail
6. Admin dashboard: usage & model performance metrics

**v1.1**

- Customizable rule sets (allow admins to create compliance rules)
- Bulk upload & batch processing
- Semantic search across uploaded contracts

**v2**

- Fine-tuning UI for model improvements + active learning (labeling corrections)
- Connectors: Google Drive, Box, OneDrive
- Multi-language support (start with English)

### 3.4 Success metrics

- Mean time to finish processing a standard 30-page contract: <= X minutes (depends on infra)
- Precision/Recall for clause classification: target > 85% for major clause types
- User satisfaction (CSAT) > 4.2/5 after pilot
- Number of contracts processed per month (usage target)

### 3.5 Security & compliance

- Data encryption at rest (S3 + MongoDB encryption) and in transit (TLS)
- Access controls + audit logs for all document access/actions
- Option for on-premises deployment for enterprise clients
- GDPR and data residency considerations

## 4. System Design & Architecture

### 4.1 High-level components

- **Frontend (React)** — UI, file upload, previews, dashboard, reviewer tools
- **API Gateway (Flask)** — Auth, session management, API endpoints, rate limiting
- **Worker & ML Orchestrator** — Celery workers: text extraction, NLP pipeline, model inference
- **ML Service** — Hugging Face models hosted either via HF Inference API or self-hosted model server (FastAPI + `transformers` + GPU)
- **Datastore** — MongoDB for documents, extracted data, annotations, user metadata
- **Object Storage** — S3 for raw files and generated reports
- **Cache & Broker** — Redis
- **Auth Provider** — OAuth2 / OIDC provider
- **Monitoring & Logging** — Prometheus / Grafana, ELK

```
[Client] ⇄ [API (Flask)] ⇄ [Auth Provider]
                  ⇄ [MongoDB]
                  ⇄ [S3]
                  ⇄ [Redis (Celery broker)]
                  ⇄ [Worker Pool] ⇄ [ML Service]
```

### 4.2 Data flow (detailed)

1. User uploads file via frontend -> direct S3 upload (presigned URL) or through API.
2. API registers file metadata in MongoDB and enqueues a job to process the document.
3. Worker picks up job:
   - Extract text (pdfminer / Tika / LibreOffice for DOCX)
   - Segment into clauses (rule-based heuristics + ML sentence boundary detection)
   - For each clause: call classifier (HF model) to detect clause type(s) and risk score
   - Optionally call QA/generation model to propose remediation language
   - Store clause objects and analysis results in MongoDB
4. Frontend polls or uses WebSocket to show progress. Once complete, user reviews findings.
5. User actions (comment, accept/override suggestion) are saved as annotations and can be used for future model fine-tuning.

### 4.3 ML model design

**Tasks & model choices**

- _Clause classification_: fine-tuned transformer classifier (e.g., `deberta-xl` / `roberta-large` fine-tuned on labeled clause dataset)
- _Risk scoring_: small regressor head or heuristic + classifier confidence
- _Remediation text_: instruction-following LLM (e.g., T5/Flan or HF Inference LLM) with prompt templates
- _Semantic search / similarity_: `sentence-transformers` embeddings + vector store (Milvus, Pinecone, or simple FAISS)

**Inference patterns**

- Batch classification for clauses to reduce latency & cost
- Cache frequent prompts/responses for repeated clauses
- Use a lower-cost smaller LLM for suggestion generation with an option to use a higher-accuracy model on-demand

### 4.4 Scalability & performance considerations

- Use horizontal scaling for workers and the inference service with autoscaling on CPU/GPU
- Use batching and async processing for inference calls to maximize GPU utilization
- Use a vector DB (Milvus / Pinecone) if semantic search is a priority and data grows large
- Implement rate-limiting and request quotas for API

### 4.5 Fault tolerance & backups

- MongoDB replica set + periodic backups
- Multi-AZ S3 / replication for file storage
- Retry logic for failed jobs and dead-letter queue for persistent failures

## 5. API Design (example endpoints)

### Auth

- `POST /auth/login` — login (or OIDC redirect)
- `POST /auth/refresh` — refresh token

### Files & processing

- `POST /files/presign` — returns S3 presigned URL for direct upload
- `POST /files` — register uploaded file (body: {key, filename, metadata}) -> enqueues job
- `GET /files/{id}` — file metadata & processing state
- `GET /files/{id}/clauses` — list of extracted clauses
- `GET /clauses/{id}` — clause detail, classification, risk score, suggestions
- `POST /clauses/{id}/annotation` — user override / comment
- `POST /files/{id}/export` — generate PDF/CSV report

### Admin

- `GET /admin/usage` — usage metrics
- `POST /rules` — create compliance rule
- `GET /models` — list model versions and metrics

## 6. Data Models (MongoDB documents)

### File

```json
{
  "_id": "ObjectId",
  "owner_id": "userId",
  "filename": "contract.pdf",
  "s3_key": "files/userid/xxx.pdf",
  "status": "uploaded | processing | done | failed",
  "created_at": "",
  "processed_at": "",
  "pages": 12
}
```

### Clause

```json
{
  "_id": "ObjectId",
  "file_id": "ObjectId",
  "text": "...",
  "start_offset": 120,
  "end_offset": 320,
  "clause_type": "indemnity",
  "risk_score": 0.78,
  "suggestions": [{ "model": "t5-xxl", "text": "..." }],
  "annotations": [
    { "user_id": "", "action": "accepted|rejected|edited", "comment": "" }
  ]
}
```

### Rule

```json
{
  "name": "No broad indemnity",
  "description": "If indemnity > X, flag as high risk",
  "conditions": { ... },
  "severity": "high|medium|low",
  "created_by": ""
}
```

## 7. Folder Structure (monorepo suggestion)

```
/legelease
├─ /frontend                # React + TypeScript
│  ├─ /public
│  ├─ /src
│  │  ├─ /components
│  │  ├─ /pages
│  │  ├─ /hooks
│  │  ├─ /services   # api wrappers
│  │  └─ main.tsx
│  └─ package.json
│
├─ /backend                 # Flask API
│  ├─ /app
│  │  ├─ /api             # blueprints/endpoints
│  │  ├─ /models          # pydantic or mongo models
│  │  ├─ /services        # file handling, s3 helpers
│  │  ├─ /workers         # celery tasks
│  │  ├─ /ml              # lightweight wrappers for calling ML service
│  │  └─ app.py
│  ├─ requirements.txt
│  └─ Dockerfile
│
├─ /ml-service              # model server (if self-hosting)
│  ├─ /models              # saved model artifacts
│  ├─ server.py            # FastAPI wrapper for inference
│  └─ Dockerfile
│
├─ /workers                # celery/RQ worker code (if separate)
│
├─ /infrastructure        # terraform / k8s manifests / helm charts
│
├─ /scripts
│
└─ docker-compose.yml
```

## 8. Implementation Roadmap & Milestones

### Week 0 — Planning

- Finalize PRD, choose models and hosting approach

### Weeks 1–2 — Core backend + storage

- Setup Flask project, auth, S3, MongoDB
- Implement file upload flow & presigned URLs

### Weeks 3–4 — Processing pipeline

- Implement text extraction, clause segmentation, and worker queue
- Integrate basic HF classifier (proof-of-concept)

### Weeks 5–6 — Frontend MVP

- Upload UI, progress view, clause list, clause viewer
- Export reports and basic admin UI

### Weeks 7–8 — Model improvements & polish

- Improve model accuracy, add remediation suggestions
- Add RBAC, audit logs, monitoring, and CI/CD

## 9. Risks & Mitigations

- **Data sensitivity**: allow enterprise on-prem deployment or private cloud; encrypt data; strict RBAC.
- **Model accuracy**: define human-in-the-loop workflow; keep user override recordings to retrain models.
- **Costs**: LLM inference can be expensive — provide model tiering and on-demand generation.
- **False positives/negatives**: allow admins to tune rule thresholds and review annotations.

## 10. Next Steps / Deliverables

- Detailed React component layout & wireframes
- Flask API skeleton with example endpoints & Postman collection
- Celery worker + sample clause-classification pipeline using a Hugging Face model stub
- Terraform sample for infra (S3, MongoDB Atlas, Redis)
