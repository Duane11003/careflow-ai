
# CareFlow AI — System Architecture

## 1. Architecture Overview

CareFlow AI uses a full-stack architecture consisting of a React frontend, FastAPI backend, PostgreSQL database, AWS Cognito authentication, and a background document-ingestion worker.

### System Components

| Component | Responsibility |
|---|---|
| React | User interface and application interactions |
| Redux Toolkit | Frontend state management |
| RTK Query | API requests, caching, and server state |
| FastAPI | REST APIs and business logic |
| SQLAlchemy | Database access and ORM |
| PostgreSQL | Persistent application data |
| Alembic | Database schema migrations |
| AWS Cognito | Authentication and identity management |
| Python worker | Background document ingestion |
| Local filesystem | Original PDF storage |

The background worker is currently under development.

### High-Level Architecture

```text
React / TypeScript
        |
        | REST API + JWT
        v
      FastAPI <--------> AWS Cognito (JWT verification)
        |
        v
    PostgreSQL
        ^
        |
  Background Worker
        |
        v
 Document Processing Service
        |
        v
   PDF File Storage
```

Future components include pgvector, OpenAI APIs, MCP servers, AI agents, Amazon S3, and potentially Amazon SQS.

---

## 2. Frontend Architecture

### Technology

- React.
- TypeScript.
- Vite.
- Redux Toolkit.
- RTK Query.

### Responsibilities

- Render healthcare dashboard interfaces.
- Manage authentication interactions.
- Request authorized patient information.
- Display medications, appointments, and discharge records.
- Handle loading and error states.
- Manage application and server state.
- Present future AI-generated information and citations.

### State Management

RTK Query manages API-related server state, including:

- Data fetching.
- Request caching.
- Loading states.
- Error states.
- Cache invalidation where applicable.

Avoid duplicating RTK Query server state in independent Redux slices without a clear reason.

Use additional client-side state management when application interactions require it.

---

## 3. Backend Architecture

### Technology

- Python.
- FastAPI.
- SQLAlchemy 2.x.
- PostgreSQL.
- Alembic.

### Separation of Responsibilities

| Layer | Responsibility |
|---|---|
| Routers | HTTP request handling and response construction |
| Schemas | Request and response validation |
| Models | Database entity definitions |
| Services | Business logic and reusable operations |
| Auth | Authentication and authorization |
| Workers | Background job discovery and execution |
| Database | Session and connection management |

Keep reusable business logic independent of HTTP request handling where possible.

### Database Session Management

FastAPI endpoints use dependency injection:

```python
Depends(get_db)
```

Standalone services and background workers use:

```python
with SessionLocal() as db:
    ...
```

`SessionLocal` is the configured SQLAlchemy session factory.

Background workers do not depend on FastAPI's request lifecycle.

The component that owns a transaction is responsible for committing or rolling it back.

---

## 4. Authentication & Authorization

AWS Cognito manages user identity and authentication.

FastAPI validates JWT access tokens and enforces authorization.

### Authorization Layers

1. Authentication establishes user identity.
2. Role-based authorization determines allowed operations.
3. Patient-level authorization determines which patient records can be accessed.

A valid JWT and an allowed role do not automatically authorize access to every patient.

### Application Roles

- `clinician`
- `care_coordinator`
- `pharmacist`
- `admin`

Role permissions are defined on the backend.

Clinicians and care coordinators can upload documents when authorized for the relevant patient.

Pharmacists cannot upload documents.

Administrators do not automatically have document-upload permissions.

### Future User Provisioning

Implement administrator-managed Cognito invitations.

The frontend must never directly perform privileged AWS administrative operations.

FastAPI will verify administrator permissions before creating users, assigning groups, or managing patient access.

Future RAG retrieval and AI tools must preserve these authorization boundaries.

---

## 5. Database Architecture

PostgreSQL is the primary persistent data store.

Application entities include:

- Patients.
- Medications.
- Appointments.
- Discharge records.
- Patient assignments.
- Documents.
- Document chunks.

SQLAlchemy manages ORM access.

Alembic manages schema migrations.

### Document Model

The `documents` table stores document metadata and processing state.

Relevant fields include:

- `id`
- `patient_id`
- `filename`
- `storage_path`
- `status`
- `error_message`
- `created_at`

Document statuses:

- `PENDING`
- `PROCESSING`
- `READY`
- `FAILED`

The error message field is limited to 500 characters.

### Document Chunk Model

Database table:

`document_chunks`

Columns:

| Column | Responsibility |
|---|---|
| id | Primary key |
| patient_id | Foreign key to patients |
| document_id | Foreign key to documents |
| text | Extracted chunk text |
| page | Original PDF page number |
| chunk_index | Sequential position within the document |

Unique constraint:

```sql
UNIQUE(document_id, chunk_index)
```

Migration:

`212e6b341cd5_add_document_chunks_table.py`

The migration was successfully applied.

### Future Vector Storage

Use PostgreSQL with the pgvector extension.

Embeddings may be stored directly in the `document_chunks` table.

The initial planned embedding model is OpenAI `text-embedding-3-small`, which defaults to 1,536 dimensions.

Avoid introducing a separate vector database unless justified by requirements.

---

## 6. Document Ingestion Architecture

### Target Pipeline

```text
PDF Upload
    |
    v
Document Validation
    |
    v
Original PDF Storage
    |
    v
Document Metadata (PENDING)
    |
    v
Background Worker Claims Document
    |
    v
Document Status (PROCESSING)
    |
    v
PDF Text Extraction
    |
    v
Page-Aware Chunking
    |
    v
Chunk Persistence
    |
    +---- Success ----> READY
    |
    +---- Failure ----> FAILED
```

Upload, extraction, chunking, persistence, and document processing are implemented.

Job claiming and continuous worker polling remain under development.

### Document Upload

Endpoint:

`POST /api/patients/{patient_id}/documents`

Responsibilities:

- Validate authentication.
- Validate role permissions.
- Validate patient access.
- Validate uploaded files.
- Save the original PDF.
- Persist document metadata.
- Return document information.

Validation includes:

- Maximum file size of 10 MiB.
- PDF file-signature validation using `%PDF-`.
- Filename validation.

Original files are saved using UUID-based storage filenames.

Storage location:

`backend/storage/documents/`

This directory is excluded from Git.

New documents have status `PENDING`.

PDF-signature validation is not a comprehensive file-safety mechanism. Additional parser and resource protections remain future hardening tasks.

### PDF Text Extraction

File:

`backend/app/services/document_extraction_service.py`

Function:

```python
extract_document_text(file_path)
```

Responsibilities:

- Open PDFs using pypdf.
- Extract text page by page.
- Preserve original page numbers.
- Skip empty and whitespace-only pages.
- Return typed extraction results.

Data structure:

```python
class ExtractedPage(TypedDict):
    page: int
    text: str
```

Extraction is independent of database persistence and embedding generation.

Scanned PDFs requiring OCR are not currently supported.

### Document Chunking

File:

`backend/app/services/document_chunking_service.py`

Function:

```python
chunk_document(...)
```

Default configuration:

| Setting | Value |
|---|---|
| Chunk size | 500 words |
| Chunk overlap | 50 words |
| Chunking strategy | Page-aware, word-based |

Responsibilities:

- Split extracted text into chunks.
- Preserve original page numbers.
- Preserve document and patient identifiers.
- Assign sequential chunk indices.
- Validate chunk-size and overlap arguments.

Data structure:

```python
class DocumentChunk(TypedDict):
    document_id: int
    patient_id: int
    page: int
    chunk_index: int
    text: str
```

Chunks do not overlap across page boundaries.

The algorithm is deterministic and independent of database persistence and OpenAI APIs.

Future improvements include token-aware splitting and retrieval-quality evaluation.

### Document Chunk Persistence

File:

`backend/app/services/document_chunk_persistence_service.py`

Function:

```python
save_document_chunks(
    db,
    document_id,
    patient_id,
    chunks,
) -> int
```

Responsibilities:

1. Confirm the document exists.
2. Validate patient ownership.
3. Validate incoming chunk metadata.
4. Delete previously persisted chunks.
5. Insert replacement chunks.
6. Flush database changes.
7. Return the persisted chunk count.

The service uses `db.flush()` rather than `db.commit()`.

Exceptions propagate to the calling service.

The calling service owns transaction management.

Replacing chunks rather than appending them prevents obsolete or duplicated chunks during reprocessing.

### Document Processing Service

File:

`backend/app/services/document_processing_service.py`

Interface:

```python
def process_document(document_id: int) -> None:
    ...
```

Responsibilities:

- Create a database session.
- Retrieve document metadata.
- Validate document existence.
- Require status `PROCESSING`.
- Extract PDF text.
- Reject documents without extractable text.
- Generate chunks.
- Persist chunks.
- Mark successful documents `READY`.
- Clear previous error messages.
- Roll back failed transactions.
- Mark unsuccessful documents `FAILED`.
- Persist generic failure messages.
- Log processing outcomes.

Missing documents and documents with invalid processing statuses raise `ValueError` before entering the processing exception handler.

The stored failure message is:

`Document processing failed`

Broad exception handling is intentional at the processing boundary.

Ruff's BLE001 rule is suppressed locally for this exception handler.

Success logging occurs outside the processing exception boundary.

---

## 7. Background Worker Architecture

File:

`backend/app/workers/document_ingestion_worker.py`

**Status: Under development**

### Separate Job Delivery from Job Processing

Job delivery determines when and which document is processed.

Job processing determines how the document is processed.

These responsibilities must remain independent.

### Job Delivery

Planned interfaces:

```python
def claim_next_pending_document() -> int | None:
    ...

def run_worker() -> None:
    ...
```

Responsibilities:

- Discover pending documents.
- Atomically claim documents.
- Transition claimed documents to `PROCESSING`.
- Dispatch document IDs to the processing service.
- Poll for additional jobs.
- Handle operational failures.
- Manage worker lifecycle and shutdown.

### Initial Infrastructure

Use a dedicated Python worker process that polls PostgreSQL.

Do not introduce Redis or Celery without a clear need.

Multiple instances of the same worker may eventually run concurrently.

### Atomic Job Claiming

Planned approach:

- Query documents with status `PENDING`.
- Order documents deterministically by `created_at` and `id`.
- Acquire a PostgreSQL row-level lock.
- Use `FOR UPDATE SKIP LOCKED`.
- Change the selected document to `PROCESSING`.
- Commit the claim.
- Return the claimed document ID.
- Return `None` when no pending documents are available.

The claim transaction must finish before document processing begins.

### Future Message Queue

Amazon SQS may eventually replace PostgreSQL polling.

The existing processing service should remain reusable:

```python
process_document(document_id)
```

Changing the delivery mechanism should not require rewriting extraction, chunking, or persistence.

Future queue design must consider idempotency, retries, visibility timeouts, and dead-letter queues.

---

## 8. Transaction Management

### Caller-Owned Transactions

Lower-level persistence services should not independently commit when their operations belong to a larger business transaction.

The document processing service owns the transaction for chunk persistence and document status updates.

### Transaction 1 — Job Claiming

Planned:

1. Locate a pending document.
2. Acquire a row-level lock.
3. Change status to `PROCESSING`.
4. Commit.
5. Release the lock.

Do not hold the job-claiming lock during PDF extraction or chunking.

### Transaction 2 — Document Processing

Implemented:

1. Extract document text.
2. Generate chunks.
3. Delete existing chunks.
4. Insert replacement chunks.
5. Flush changes.
6. Change document status to `READY`.
7. Clear previous error messages.
8. Commit.

Chunk changes and the `READY` status are committed atomically.

### Failure Transaction

Implemented:

1. Roll back the failed processing transaction.
2. Change document status to `FAILED`.
3. Store a generic error message.
4. Commit the failure status separately.

Failed chunk replacement preserves previously committed chunks.

### Status Lifecycle

```text
PENDING
   |
   v
PROCESSING
   |
   +---- Success ----> READY
   |
   +---- Failure ----> FAILED
```

Retry and recovery transitions remain to be designed.

The current `READY` status indicates successful text ingestion, not embedding readiness.

---

## 9. Testing Architecture

Backend tests use an in-memory SQLite database for existing service and API tests.

The shared test configuration is defined in:

`backend/tests/conftest.py`

### Testing Approach

- Test business logic independently of HTTP endpoints where appropriate.
- Test API authentication and authorization.
- Use real database operations for persistence tests.
- Mock external dependencies when testing orchestration.
- Verify failure behavior and transaction rollback.
- Test transaction ownership explicitly.

Document processing tests use:

- Real chunking logic.
- Real chunk persistence.
- Mocked PDF extraction.
- Overridden SessionLocal.
- Simulated database failures.

SQLite tests do not verify PostgreSQL-specific row-locking behavior.

Concurrent job claiming will require PostgreSQL-backed integration tests.

---

## 10. Future AI Architecture

### Retrieval-Augmented Generation

Planned flow:

```text
Authorized User Question
        |
        v
Patient Authorization
        |
        v
Query Embedding
        |
        v
Patient-Scoped Vector Search
        |
        v
Relevant Document Chunks
        |
        v
RAG Context Construction
        |
        v
LLM Response + Source Citations
```

Retrieved documents and chunks must remain within the user's authorized patient scope.

### Tool Calling

Expose controlled backend tools for:

- Patient information.
- Medications.
- Appointments.
- Discharge information.

Tool execution must independently enforce authorization.

### MCP

Explore MCP as a standardized interface for tool integration.

Include an MCP Code Mode experiment using sandboxed code to orchestrate multiple read-only tool calls.

### Multi-Agent Orchestration

Establish a single-agent baseline before introducing multiple specialized agents.

Evaluate multi-agent architecture based on:

- Response quality.
- Reliability.
- Latency.
- Cost.
- Operational complexity.

### AI Reliability

Future architecture must incorporate:

- Prompt caching.
- Retrieval evaluation.
- Response evaluation.
- Tracing.
- Cost monitoring.
- Prompt-injection defenses.
- Tool-call authorization.
- Secure error handling.

---

## 11. Key Architecture Principles

### PostgreSQL as the Primary Data Store

Store structured healthcare information, document metadata, extracted chunks, and future embeddings in PostgreSQL.

### Separation of Concerns

Keep HTTP handling, business logic, persistence, and background execution separate.

### Transactional Consistency

Related database changes should succeed or fail together.

### Deterministic Processing

Document chunking and replacement should support repeat processing without introducing obsolete or duplicate chunks.

### Authorization at Multiple Layers

Enforce authentication, role permissions, and patient-level access independently.

### Safe Error Handling

Avoid exposing raw exception messages, sensitive information, internal file paths, or database details.

### Incremental Complexity

Introduce additional infrastructure only when requirements justify it.

---

## 12. Known Limitations

- OCR is not implemented.
- PDF validation is not comprehensive.
- Original files use local storage.
- Atomic job claiming is not implemented.
- Continuous worker polling is not implemented.
- Abandoned processing jobs are not recovered.
- Automatic retries are not implemented.
- Database outages may prevent failure-status persistence.
- PostgreSQL concurrency tests remain outstanding.
- Embedding generation is not implemented.
- RAG and AI orchestration are not implemented.

---

## 13. Important Repository Files

```text
backend/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── auth/
│   │   ├── dependencies.py
│   │   └── patient_access.py
│   ├── models/
│   │   ├── document.py
│   │   └── document_chunk.py
│   ├── routers/
│   │   ├── patients.py
│   │   └── documents.py
│   ├── services/
│   │   ├── document_storage_service.py
│   │   ├── document_validation_service.py
│   │   ├── document_extraction_service.py
│   │   ├── document_chunking_service.py
│   │   ├── document_chunk_persistence_service.py
│   │   └── document_processing_service.py
│   └── workers/
│       └── document_ingestion_worker.py
├── alembic/
│   ├── env.py
│   └── versions/
├── storage/
│   └── documents/
└── tests/
    ├── conftest.py
    ├── test_document_chunk_persistence_service.py
    └── test_document_processing_service.py
```

This is a conceptual view of relevant repository files, not an exhaustive listing.

---

## 14. Architecture Decision Records

Architecture Decision Records (ADRs) document significant architectural decisions and their trade-offs.

Existing ADR:

- [001 — Document Ingestion Architecture](adr/001-document-ingestion-architecture.md)

The existing ADR was previously marked Proposed and should be reviewed as its decisions are implemented.

Update relevant ADRs when significant architectural decisions change.
