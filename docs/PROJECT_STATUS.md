
# CareFlow AI — Project Status & Development Roadmap

**Last updated:** January 2, 2027  
**Repository:** https://github.com/Duane11003/careflow-ai  
**Current phase:** Phase 5 — Document Ingestion Pipeline  
**Current milestone:** Background Ingestion Worker  
**Recommended working branch:** `feat/document-ingestion-worker`  
**Backend tests:** 90 passing at the last confirmed test run

---

## 1. Project Overview

CareFlow AI is a full-stack, AI-powered healthcare care-coordination dashboard.

The application manages synthetic patient information, medications, appointments, discharge records, and clinical documents. It will eventually use retrieval-augmented generation (RAG), LLM tool calling, MCP, and multi-agent orchestration to help authorized healthcare professionals understand patient discharge readiness and follow-up requirements.

### Primary Goal

Build a production-oriented portfolio project demonstrating skills relevant to a **Senior Frontend Engineer transitioning into AI Engineering / AI Frontend Engineering**.

The project should demonstrate more than basic LLM API integration. It should include system architecture, state management, backend services, database design, secure authorization, document processing, AI orchestration, cloud deployment, and engineering trade-offs.

### Development Preferences

- Work incrementally, one focused engineering task at a time.
- The developer should implement most application logic and receive guidance and code review.
- Complete, paste-ready code is acceptable for test files, repetitive UI markup, and utility algorithms when requested.
- Explain architectural decisions and important trade-offs.
- Avoid excessive complexity without a clear benefit.
- Maintain meaningful commit points and focused pull requests.
- Prioritize functionality and backend architecture before extensive UI styling.
- Include automated tests for meaningful functionality.
- Prefer concise technical explanations.

---

## 2. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Frontend API state | Redux Toolkit, RTK Query |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy 2.x |
| Migrations | Alembic |
| Local infrastructure | Docker Compose |
| Authentication | AWS Cognito |
| Authorization | Cognito groups, RBAC, patient-level assignments |
| PDF processing | pypdf |
| Embeddings (planned) | OpenAI `text-embedding-3-small` |
| Vector storage (planned) | PostgreSQL with pgvector |
| LLM orchestration (planned) | OpenAI SDK / Agents SDK |
| Tool integration (planned) | Function calling, MCP |
| Cloud infrastructure (planned) | AWS |
| CI/CD (planned) | GitHub Actions |
| Styling (planned) | Tailwind CSS |

All development and testing should use synthetic healthcare data, not real patient PHI.

---

## 3. Completed Development Phases

### Phase 1 — Full-Stack Foundation

**Status: Complete**

Implemented:

- React application using TypeScript and Vite.
- FastAPI backend.
- API routing and CORS/development proxy configuration.
- Initial patient API integration.
- RTK Query integration for frontend data fetching.
- Redux store configuration.
- Loading and error states.
- Patient-list UI and basic filtering.

**Architecture:** React communicates with FastAPI over REST endpoints.

### Phase 2 — Database Architecture

**Status: Complete**

Implemented:

- PostgreSQL database.
- Docker Compose for local infrastructure.
- SQLAlchemy ORM.
- SQLAlchemy session management.
- Alembic migrations.
- Database-backed application entities.

**Architecture:** PostgreSQL is the primary persistent data store.

### Phase 3 — Healthcare Domain APIs

**Status: Complete**

Implemented synthetic healthcare domain models and API endpoints covering:

- Patients.
- Medications.
- Appointments.
- Discharge records.

Backend supports retrieving structured healthcare information.

### Phase 4 — Authentication & Authorization

**Status: Complete**

Implemented:

- AWS Cognito authentication.
- Frontend login and logout.
- JWT access token validation in FastAPI.
- Bearer token integration with RTK Query.
- Cognito group-based roles.
- Role-based permission checks.
- Patient-level assignment and authorization.
- Protected patient APIs.
- Patient-directory filtering according to authorization.
- Backend authentication and authorization tests.

#### Application Roles

- `clinician`
- `care_coordinator`
- `pharmacist`
- `admin`

Role permissions are defined in the backend.

Existing document-upload rules:

- Clinicians can upload documents.
- Care coordinators can upload documents.
- Pharmacists cannot upload documents.
- Admins do not automatically have document-upload permission.

Patient access must also be checked independently of role permissions.

**Important:** A valid JWT and an allowed role do not necessarily authorize access to a particular patient.

### Phase 5 — Document Ingestion

**Status: In progress**

#### Completed: Document upload

Implemented:

- `Document` SQLAlchemy model.
- Alembic migration for documents.
- Local PDF file storage.
- UUID-based storage filenames.
- PDF validation.
- Maximum file size of 10 MiB.
- File-signature validation using `%PDF-`.
- Filename validation.
- Authorized upload endpoint.
- Document metadata persistence.
- Initial database-failure cleanup.
- Upload API tests.

Upload endpoint:

`POST /api/patients/{patient_id}/documents`

The endpoint saves the PDF, creates a document record, and returns metadata.

New documents initially have status `pending`.

Original PDFs are stored in:

`backend/storage/documents/`

This directory is excluded from Git.

**Security limitation:** A PDF signature check is not a comprehensive safety check. More robust PDF validation and resource protections remain future hardening tasks.

#### Completed: PDF text extraction

File:

`backend/app/services/document_extraction_service.py`

Function:

`extract_document_text(file_path)`

Responsibilities:

- Open the saved PDF using `pypdf`.
- Extract text page by page.
- Skip empty or whitespace-only pages.
- Preserve original page numbers.
- Return typed page information.

`ExtractedPage` structure:

```python
class ExtractedPage(TypedDict):
    page: int
    text: str
```

Limitations:

- Scanned/image-only PDFs are not supported by OCR.
- The extractor returns no text for pages without extractable text.
- Real-world parser integration and malformed-PDF tests can be expanded.

#### Completed: Document chunking

File:

`backend/app/services/document_chunking_service.py`

Function:

`chunk_document(...)`

Responsibilities:

- Split extracted page text into word-based chunks.
- Default chunk size: 500 words.
- Default overlap: 50 words.
- Preserve page numbers.
- Preserve document and patient identifiers.
- Assign sequential chunk indices.
- Validate chunk-size and overlap arguments.

`DocumentChunk` TypedDict:

```python
class DocumentChunk(TypedDict):
    document_id: int
    patient_id: int
    page: int
    chunk_index: int
    text: str
```

Chunking is page-aware. Chunks do not overlap across page boundaries.

The chunking algorithm is deterministic and independent of OpenAI, embedding APIs, and database persistence.

**Future optimization:** Token-aware splitting and retrieval-quality evaluation.

#### Completed: Document chunk persistence

Files:

- `backend/app/models/document_chunk.py`
- `backend/app/services/document_chunk_persistence_service.py`
- `backend/tests/test_document_chunk_persistence_service.py`

Database table:

`document_chunks`

Columns:

- `id` — Primary key.
- `patient_id` — Foreign key to `patients.id`.
- `document_id` — Foreign key to `documents.id`.
- `text` — PostgreSQL `TEXT`.
- `page` — Original PDF page number.
- `chunk_index` — Sequential position within the document.

Constraint:

`UNIQUE(document_id, chunk_index)`

Migration:

`212e6b341cd5_add_document_chunks_table.py`

Migration was applied successfully and confirmed as Alembic head.

Persistence function:

`save_document_chunks(db, document_id, patient_id, chunks) -> int`

Responsibilities:

1. Confirm the document exists and belongs to the patient.
2. Validate all incoming chunk metadata.
3. Delete previously persisted chunks for that document.
4. Insert replacement chunks.
5. Commit in one database transaction.
6. Roll back on SQLAlchemy errors.
7. Return the number of persisted chunks.

The replace-and-insert behavior supports reprocessing a document without retaining obsolete chunks.

Six persistence tests passed, including replacement and rollback behavior.

**Architectural consideration:** The persistence function currently owns its transaction. This may need refactoring when chunk persistence and document-status updates must be committed atomically.

#### Testing status

At the last confirmed run:

**90 backend tests passing.**

Test coverage includes the existing healthcare APIs, authentication/authorization, document validation and storage, extraction, chunking, and persistence.

---

## 4. Current Task — Background Ingestion Worker

**Phase:** 5.9  
**Status:** Not yet implemented  
**Recommended branch:** `feat/document-ingestion-worker`

### Goal

Connect the existing document-processing services into a background ingestion pipeline.

### Target Workflow

1. User uploads PDF through FastAPI.
2. API saves PDF and creates a document with status `pending`.
3. A background worker discovers a pending document.
4. Worker atomically claims the document and changes status to `processing`.
5. Processing service loads document metadata.
6. PDF text is extracted.
7. Extracted text is chunked.
8. Chunks are saved to PostgreSQL.
9. Document is marked `ready` when processing succeeds.
10. If processing fails, the document is marked `failed` and an error is recorded.

### Architecture Decision: Separate Job Delivery from Job Processing

Use two separate responsibilities.

**Job delivery:**

- Locate pending documents.
- Atomically claim jobs.
- Hand document IDs to the processing function.

**Job processing:**

- Load document metadata.
- Validate processing state.
- Extract text.
- Chunk text.
- Persist chunks.
- Update document status.
- Handle processing failures.

Illustrative interfaces:

```python
def claim_next_pending_document() -> int | None:
    ...

def process_document(document_id: int) -> None:
    ...
```

These are intended interfaces, not completed implementations.

### Initial Worker Infrastructure

Start with a dedicated Python worker process that polls PostgreSQL.

Do not introduce Redis or Celery unless a clear need emerges.

Use PostgreSQL row locking and `FOR UPDATE SKIP LOCKED` or an equivalent atomic-claim strategy so multiple workers cannot claim the same pending document.

### Database Session Management

FastAPI endpoints use dependency injection through `Depends(get_db)`.

Background workers use SQLAlchemy's configured `SessionLocal` session factory directly.

Example:

```python
with SessionLocal() as db:
    document = db.get(Document, document_id)
```

The worker must manage the session lifecycle and transactions explicitly.

### Important Decisions Still Required

- Where the worker entrypoint and processing functions live.
- How the worker claims a document atomically.
- Transaction boundaries between chunk persistence and status updates.
- Recovery of jobs abandoned in `processing` after worker crashes.
- Retry limits and backoff.
- Handling corrupted PDFs and documents without extractable text.
- Safe error messages and logging.
- Worker shutdown and operational configuration.
- Whether to add lease timestamps or attempt counters to the `documents` table.
- How to test concurrent claims and recovery.

### Current Starting Point

A `document_ingestion_worker.py` file is being introduced.

The developer recently discussed how `SessionLocal` provides standalone worker access to PostgreSQL.

**Next coding task:** Implement document claiming/session management before connecting the extraction pipeline.

Do not assume the polling loop, claim function, or processing function has already been completed.

---

## 5. Remaining Roadmap

### Phase 5 — Finish Document Ingestion

**Status: In progress**

Remaining work:

- [ ] Implement background ingestion processing.
- [ ] Implement database-backed job polling.
- [ ] Implement atomic document claims.
- [ ] Connect extraction, chunking, and persistence.
- [ ] Update document processing statuses.
- [ ] Handle processing failures.
- [ ] Implement retries and recovery.
- [ ] Prevent concurrent duplicate processing.
- [ ] Define transaction ownership and consistency.
- [ ] Add worker tests.
- [ ] Add integration tests for the complete ingestion workflow.
- [ ] Update architecture documentation.

A document should be marked ready only after the processing required by the current phase has completed successfully. Embedding readiness will be added in Phase 6.

### Phase 5A — User Provisioning & Administration

**Status: Planned — NEW REQUIREMENT**

**Priority:** After Phase 5, before more advanced frontend AI features.

#### Problem

Currently, test users are manually created through the AWS Cognito console.

This is not an acceptable end-user onboarding workflow.

Users must be able to obtain application accounts without accessing the AWS console.

#### Architectural Decision

Prefer **administrator-managed user invitations** over unrestricted public registration.

CareFlow AI has healthcare-specific roles and patient permissions, so account provisioning must be controlled.

#### Planned Workflow

1. An authorized administrator opens the user-management dashboard.
2. Admin enters the user's email and selects a role.
3. React sends a protected request to FastAPI.
4. FastAPI verifies administrative permissions.
5. Backend invokes AWS Cognito user-management APIs.
6. Cognito creates the account and sends an invitation.
7. User completes initial password setup and authentication.
8. Admin assigns the user to appropriate patients.

#### Planned Backend Capabilities

- Protected user-creation endpoint, e.g. `POST /api/admin/users`.
- Integration with Cognito `AdminCreateUser`.
- Cognito group assignment.
- Role validation.
- User listing.
- User activation/deactivation.
- Patient assignment management.
- Appropriate error handling and audit logging.
- Tests for authorization, duplicate accounts, and provisioning failures.

#### Planned Frontend Capabilities

- Admin-only user management page.
- Invite-user form.
- Role selection.
- User directory.
- User status display.
- Patient assignment controls.
- First-login and invitation UX.

#### Security Requirements

- Never expose privileged AWS credentials to the frontend.
- Enforce admin permissions in FastAPI.
- Enforce server-side role and patient assignment rules.
- Prevent ordinary users from escalating privileges.
- Avoid granting users unrestricted patient access by default.
- Log sensitive administrative actions.

### Phase 6 — RAG & Vector Search

**Status: Planned**

Implement:

- PostgreSQL pgvector extension.
- Vector-enabled SQLAlchemy model and migration.
- OpenAI embeddings using `text-embedding-3-small`.
- Batch embedding generation.
- Vector persistence.
- Semantic similarity search.
- Patient-scoped retrieval.
- Document/page citations.
- RAG context construction.
- Grounded LLM answers.
- Retrieval and answer-quality tests.

**Important design decision:** PostgreSQL and pgvector are the same database system.

Text chunks live in PostgreSQL, and their embeddings will be stored using pgvector, potentially in the same `document_chunks` table.

The current planned embedding model defaults to 1,536 dimensions.

### Phase 7 — LLM Tool Calling & MCP

**Status: Planned**

Implement:

- LLM function calling.
- Backend tools for authorized healthcare data access.
- Patient-record lookup.
- Medication lookup.
- Appointment lookup.
- Discharge information lookup.
- MCP server integration.
- Authorization boundaries for tool calls.
- Experimentation with MCP Code Mode.

#### MCP Code Mode Experiment

Demonstrate a sandboxed agent-generated code workflow that orchestrates multiple read-only MCP tool calls.

Example:

Produce a synthetic patient's discharge-readiness summary by combining patient information, medications, and follow-up appointments.

The objective is to understand efficient tool orchestration while maintaining safe execution boundaries.

### Phase 8 — Multi-Agent Orchestration

**Status: Planned**

Explore specialized agents for:

- Patient information.
- Medications.
- Follow-up care.
- Discharge readiness.
- Evidence gathering and synthesis.

Implement orchestration using the OpenAI Agents SDK or an appropriate equivalent.

Evaluate whether multiple agents offer measurable benefits compared with a simpler single-agent implementation.

Do not introduce multi-agent complexity unless justified.

### Phase 9 — Frontend AI Experience

**Status: Planned**

Implement:

- React AI assistant interface.
- User questions about authorized patient records.
- Streaming AI responses.
- Loading and generation states.
- Error handling and retries.
- Source citations.
- Conversation state management.
- Integration with existing Redux Toolkit/RTK Query architecture.
- Patient context selection.
- Clear presentation of AI-generated versus source-derived information.

This phase should demonstrate advanced frontend engineering skills, not only basic chat UI development.

### Phase 10 — AI Reliability, Security & Observability

**Status: Planned**

Implement:

- Prompt caching.
- Retrieval evaluations.
- LLM response-quality evaluations.
- Tracing and observability.
- Token and API cost tracking.
- Rate limits.
- Timeouts.
- Retry policies.
- Prompt-injection defenses.
- Tool-call authorization.
- Auditability.
- Sensitive-data handling.
- Structured logs.
- Secure error reporting.
- Systematic failure testing.

Use synthetic data throughout development.

### Phase 11 — AWS Deployment & CI/CD

**Status: Planned**

Implement:

- AWS deployment architecture.
- Hosting for React frontend.
- Hosting for FastAPI backend.
- PostgreSQL infrastructure.
- Background worker deployment.
- Document storage migration to Amazon S3.
- Secure secrets/configuration management.
- Separate development and production settings.
- CI/CD using GitHub Actions.
- Automated tests in CI.
- Deployment health checks.
- Monitoring and logging.

#### Future Message Queue Architecture

Initial development uses PostgreSQL polling.

Later, consider Amazon SQS for document-processing jobs.

The ingestion function should remain reusable regardless of delivery mechanism:

```python
process_document(document_id)
```

Changing from database polling to SQS should not require rewriting document extraction, chunking, or persistence.

Consider message-delivery reliability, idempotency, retries, visibility timeouts, and dead-letter queues.

### Phase 12 — UI Polish & Portfolio Presentation

**Status: Planned**

Implement:

- Tailwind CSS styling.
- Responsive dashboard.
- Improved information architecture.
- Accessible forms and navigation.
- Clear patient and document statuses.
- Improved empty/loading/error states.
- Polished AI interactions.
- Project screenshots.
- Architecture diagrams.
- Final README.
- Deployment instructions.
- Portfolio demonstration.

This remains the final major phase, although functional UI work is permitted earlier.

---

## 6. Key Architecture Decisions

### PostgreSQL as the Primary Data Store

Store patients, documents, extracted text chunks, and future vector embeddings in PostgreSQL.

Avoid introducing a separate vector database without a strong reason.

### Separate Processing from Persistence

Document extraction and chunking should be independent of the database and OpenAI APIs.

Persistence services manage database writes.

### Separate Job Delivery from Processing

A poller or queue consumer supplies work to a processing function.

This allows the delivery infrastructure to change without rewriting ingestion logic.

### Authorization at Multiple Layers

Cognito handles identity.

Backend permission checks control allowed operations.

Patient-level authorization controls access to specific patient data.

Future RAG retrieval and AI tools must preserve patient authorization boundaries.

### Deterministic, Retryable Ingestion

Document processing should support repeat attempts without introducing duplicated or stale chunks.

Chunk replacement happens within a database transaction.

### Incremental System Complexity

Start with simpler infrastructure.

Introduce SQS, more sophisticated workers, multiple agents, or additional services only when their benefits justify the complexity.

---

## 7. Important Repository Files

### Backend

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
│   │   └── document_chunk_persistence_service.py
│   └── workers/
│       └── document_ingestion_worker.py   # Planned/in progress
├── alembic/
│   ├── env.py
│   └── versions/
├── storage/
│   └── documents/                         # Gitignored
└── tests/
```

This is a conceptual view of relevant files, not an exhaustive repository listing.

### Architecture Documentation

`docs/adr/001-document-ingestion-architecture.md`

The document-ingestion ADR describes the original-file storage, extraction, chunking, processing-state, asynchronous-worker, and security direction.

Its status was previously `Proposed`; review and update it as decisions are implemented.

---

## 8. Development Workflow

For each feature:

1. Start from the latest `main`.
2. Create a focused feature branch.
3. Implement one architectural responsibility.
4. Add appropriate tests.
5. Run the full backend test suite.
6. Review changes.
7. Commit with a descriptive message.
8. Push and create a pull request.
9. Merge into `main`.
10. Update `PROJECT_STATUS.md` when meaningful milestones or decisions change.

Useful commands:

```bash
# Run backend tests
cd backend
uv run pytest -v

# Check migration status
uv run alembic current

# Run FastAPI
uv run uvicorn app.main:app --reload
```

Start required Docker services according to the repository's Docker Compose configuration.

---

## 9. Latest Confirmed Milestones

- AWS Cognito authentication and patient-level authorization completed.
- Document upload and validation completed.
- PDF text extraction completed.
- Page-aware chunking completed.
- PostgreSQL document chunk persistence completed.
- Alembic revision `212e6b341cd5` successfully applied.
- 90 backend tests passing at the last reported run.
- Chunk persistence PR #22 merged.

Relevant merge commit:

https://github.com/Duane11003/careflow-ai/commit/f6524aedc9a7b8d774fb11f0aaab46bb90901fe0

The background ingestion worker is the next major task.

---

## 10. Instructions for Future ChatGPT Sessions

When continuing this project:

1. Read this project status file.
2. Inspect relevant current GitHub source files before proposing implementation changes.
3. Do not assume planned components have already been implemented.
4. Preserve the existing architecture unless there is a reason to change it.
5. Guide the developer incrementally instead of implementing an entire milestone at once.
6. Explain significant architecture and system-design trade-offs.
7. Keep explanations concise and relevant to Senior Frontend / AI Engineering.
8. Provide paste-ready code when explicitly requested.
9. Include tests and identify natural commit points.
10. Keep the broader roadmap in view.
11. Remember that admin-managed Cognito user creation is an explicit requirement.
12. Update this file as milestones are completed.

### Immediate Continuation

**Current phase:** Phase 5.9 — Background Ingestion Worker.

**Next task:** Design and implement a safe PostgreSQL-backed document claiming mechanism and then `process_document(document_id)`.

The latest discussion covered why a standalone worker uses SQLAlchemy `SessionLocal()` instead of FastAPI `Depends(get_db)`.

Start by reviewing `backend/app/database.py`, the `Document` model, and the existing chunk persistence service before implementing the worker.
