
# CareFlow AI — Development Roadmap

This document defines the development phases, feature requirements, and planned implementation order.

For the current coding task and confirmed test count, refer to [PROJECT_STATUS.md](PROJECT_STATUS.md).

---

## Phase 1 — Full-Stack Foundation

**Status: Complete**

- [x] React, TypeScript, and Vite scaffolding.
- [x] FastAPI backend.
- [x] REST API routing.
- [x] Frontend development proxy configuration.
- [x] Patient API integration.
- [x] Redux Toolkit configuration.
- [x] RTK Query integration.
- [x] Loading and error states.
- [x] Patient-list UI.
- [x] Basic patient filtering.

## Phase 2 — Database Architecture

**Status: Complete**

- [x] PostgreSQL database.
- [x] Docker Compose.
- [x] SQLAlchemy ORM.
- [x] Database session management.
- [x] Alembic migrations.
- [x] Database-backed application entities.

## Phase 3 — Healthcare Domain APIs

**Status: Complete**

- [x] Patient models and endpoints.
- [x] Medication models and endpoints.
- [x] Appointment models and endpoints.
- [x] Discharge record models and endpoints.
- [x] Synthetic healthcare data.
- [x] Healthcare API tests.

## Phase 4 — Authentication & Authorization

**Status: Complete**

- [x] AWS Cognito authentication.
- [x] Frontend login and logout.
- [x] JWT access token validation.
- [x] RTK Query bearer token integration.
- [x] Cognito group-based roles.
- [x] Role-based permission checks.
- [x] Patient-level assignments.
- [x] Protected patient APIs.
- [x] Authorized patient-directory filtering.
- [x] Authentication and authorization tests.

## Phase 5 — Document Ingestion Pipeline

**Status: In progress**

### Document Upload and Validation

- [x] Document SQLAlchemy model.
- [x] Alembic migration.
- [x] Authorized document-upload endpoint.
- [x] Local PDF storage.
- [x] UUID-based storage filenames.
- [x] File-size validation.
- [x] PDF-signature validation.
- [x] Filename validation.
- [x] Document metadata persistence.
- [x] Initial database-failure cleanup.
- [x] Upload API tests.

### Document Extraction

- [x] PDF text extraction using pypdf.
- [x] Page-aware extraction.
- [x] Empty-page filtering.
- [x] Typed extraction results.
- [x] Extraction tests.

### Document Chunking

- [x] Word-based chunking.
- [x] Configurable chunk size.
- [x] Configurable chunk overlap.
- [x] Page-aware chunk boundaries.
- [x] Document and patient metadata.
- [x] Sequential chunk indices.
- [x] Chunking tests.

### Document Persistence

- [x] DocumentChunk SQLAlchemy model.
- [x] Alembic migration.
- [x] PostgreSQL chunk persistence.
- [x] Document ownership validation.
- [x] Chunk metadata validation.
- [x] Transactional chunk replacement.
- [x] Caller-owned transaction management.
- [x] Persistence tests.

### Phase 5.9 — Background Ingestion Worker

- [x] Implement document processing service.
- [x] Connect extraction, chunking, and persistence.
- [x] Validate document processing state.
- [x] Implement successful status transitions.
- [x] Implement failed status transitions.
- [x] Implement safe error handling.
- [x] Separate job processing from job delivery.
- [x] Implement atomic chunk persistence and status updates.
- [x] Add document processing tests.
- [ ] Implement atomic document claiming.
- [ ] Implement PostgreSQL row-level locking.
- [ ] Prevent concurrent duplicate claims.
- [ ] Implement continuous worker polling.
- [ ] Implement polling configuration.
- [ ] Implement retries and backoff.
- [ ] Implement abandoned-job recovery.
- [ ] Implement graceful worker shutdown.
- [ ] Add worker tests.
- [ ] Add PostgreSQL concurrency tests.
- [ ] Add complete ingestion integration tests.
- [ ] Update ingestion architecture ADR.

### Future Ingestion Improvements

- OCR support for scanned documents.
- More robust PDF validation.
- Resource limits for PDF processing.
- Token-aware chunking.
- Retrieval-quality evaluation.
- Expanded malformed-PDF testing.
- Amazon S3 document storage.
- Potential migration from PostgreSQL polling to Amazon SQS.

## Phase 5A — User Provisioning & Administration

**Status: Planned**

**Priority: Complete before Phase 6.**

### Objective

Allow users to obtain application accounts without requiring manual account creation through the AWS Cognito console.

Use administrator-managed invitations rather than unrestricted public registration.

### Backend

- [ ] Protected user-creation endpoint.
- [ ] Cognito AdminCreateUser integration.
- [ ] Cognito group assignment.
- [ ] Role validation.
- [ ] User listing.
- [ ] User activation and deactivation.
- [ ] Patient assignment management.
- [ ] Error handling.
- [ ] Administrative audit logging.
- [ ] Authorization tests.
- [ ] Duplicate-account tests.
- [ ] Provisioning failure tests.

### Frontend

- [ ] Admin-only user management page.
- [ ] Invite-user form.
- [ ] Role selection.
- [ ] User directory.
- [ ] User status display.
- [ ] Patient assignment controls.
- [ ] Invitation and first-login experience.

### Security Requirements

- Never expose privileged AWS credentials to the frontend.
- Enforce administrative permissions in FastAPI.
- Validate role and patient assignments on the backend.
- Prevent privilege escalation.
- Avoid granting unrestricted patient access by default.
- Audit sensitive administrative operations.

## Phase 6 — RAG & Vector Search

**Status: Planned**

- [ ] Enable PostgreSQL pgvector extension.
- [ ] Add vector-enabled SQLAlchemy model and migration.
- [ ] Integrate OpenAI embedding generation.
- [ ] Use text-embedding-3-small initially.
- [ ] Implement batch embedding generation.
- [ ] Persist embeddings.
- [ ] Implement semantic similarity search.
- [ ] Implement patient-scoped retrieval.
- [ ] Implement document and page citations.
- [ ] Construct RAG context.
- [ ] Generate grounded LLM answers.
- [ ] Implement retrieval-quality tests.
- [ ] Implement answer-quality tests.
- [ ] Define embedding readiness and failure states.

PostgreSQL remains the primary data store. Avoid introducing a separate vector database without a clear architectural benefit.

The planned embedding model defaults to 1,536 dimensions.

## Phase 7 — LLM Tool Calling & MCP

**Status: Planned**

- [ ] Implement LLM function calling.
- [ ] Implement patient-record lookup tools.
- [ ] Implement medication lookup tools.
- [ ] Implement appointment lookup tools.
- [ ] Implement discharge information tools.
- [ ] Enforce authorization within tool execution.
- [ ] Integrate MCP servers.
- [ ] Experiment with MCP Code Mode.

### MCP Code Mode Experiment

Explore sandboxed, agent-generated code that orchestrates multiple read-only MCP tool calls.

Example use case:

Generate a synthetic patient's discharge-readiness summary by combining patient information, medications, and follow-up appointments.

Evaluate whether this approach reduces unnecessary LLM round trips while preserving execution and authorization boundaries.

## Phase 8 — Multi-Agent Orchestration

**Status: Planned**

Explore specialized agents for:

- Patient information.
- Medication information.
- Follow-up care.
- Discharge readiness.
- Evidence gathering and synthesis.

Implementation goals:

- [ ] Establish a single-agent baseline.
- [ ] Explore OpenAI Agents SDK orchestration.
- [ ] Implement specialized agents where justified.
- [ ] Implement agent handoffs or orchestration.
- [ ] Evaluate orchestration reliability.
- [ ] Compare single-agent and multi-agent approaches.

Do not introduce multi-agent complexity unless it provides measurable benefits.

## Phase 9 — Frontend AI Experience

**Status: Planned**

- [ ] React AI assistant interface.
- [ ] Patient-context selection.
- [ ] Questions about authorized patient records.
- [ ] Streaming AI responses.
- [ ] Generation and loading states.
- [ ] Error handling and retries.
- [ ] Source citations.
- [ ] Conversation state management.
- [ ] Redux Toolkit and RTK Query integration.
- [ ] Clear presentation of generated versus source-derived information.

This phase should demonstrate advanced frontend engineering rather than only basic chat UI development.

## Phase 10 — AI Reliability, Security & Observability

**Status: Planned**

- [ ] Prompt caching.
- [ ] Retrieval evaluations.
- [ ] LLM response-quality evaluations.
- [ ] Tracing and observability.
- [ ] Token and API cost tracking.
- [ ] Rate limiting.
- [ ] Timeouts.
- [ ] Retry policies.
- [ ] Prompt-injection defenses.
- [ ] Tool-call authorization.
- [ ] Auditability.
- [ ] Sensitive-data handling.
- [ ] Structured logging.
- [ ] Secure error reporting.
- [ ] Systematic failure testing.

## Phase 11 — AWS Deployment & CI/CD

**Status: Planned**

- [ ] Design AWS deployment architecture.
- [ ] Deploy React frontend.
- [ ] Deploy FastAPI backend.
- [ ] Provision PostgreSQL infrastructure.
- [ ] Deploy background worker.
- [ ] Migrate document storage to Amazon S3.
- [ ] Implement secure secrets management.
- [ ] Separate development and production configuration.
- [ ] Configure GitHub Actions.
- [ ] Run automated tests in CI.
- [ ] Implement deployment health checks.
- [ ] Implement monitoring and logging.
- [ ] Evaluate Amazon SQS for job delivery.

### Future Message Queue Architecture

Consider Amazon SQS when PostgreSQL polling is no longer sufficient.

Preserve the existing document processing service when changing the job-delivery mechanism.

Evaluate:

- Message-delivery reliability.
- Idempotency.
- Retry behavior.
- Visibility timeouts.
- Dead-letter queues.
- Operational complexity.

## Phase 12 — UI Polish & Portfolio Presentation

**Status: Planned**

- [ ] Tailwind CSS styling.
- [ ] Responsive dashboard.
- [ ] Improved information architecture.
- [ ] Accessible forms and navigation.
- [ ] Clear patient and document statuses.
- [ ] Improved empty, loading, and error states.
- [ ] Polished AI interactions.
- [ ] Project screenshots.
- [ ] Architecture diagrams.
- [ ] Final README.
- [ ] Deployment instructions.
- [ ] Portfolio demonstration.

Functional UI work is permitted throughout development. Extensive visual polish remains a later priority.
