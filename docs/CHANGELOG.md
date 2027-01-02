
# CareFlow AI — Changelog

This document records meaningful development milestones and implementation changes.

Entries are ordered from newest to oldest.

For the current development state, refer to [PROJECT_STATUS.md](PROJECT_STATUS.md).

---

## January 2, 2027

### Project Documentation Reorganization

#### Changed

- Separated project documentation into focused Markdown files.
- Reduced PROJECT_STATUS.md to the current application development state.
- Moved long-term development requirements into ROADMAP.md.
- Moved architectural decisions and implementation details into ARCHITECTURE.md.
- Moved development preferences and ChatGPT instructions into DEVELOPMENT_GUIDE.md.
- Established a chronological development history in CHANGELOG.md.

#### Documentation Decisions

- Update PROJECT_STATUS.md with every commit.
- Update CHANGELOG.md with every meaningful commit.
- Update other documentation when their respective subject matter changes.

**Suggested commit message:**

`docs: reorganize project documentation for development continuity`

### Document Processing Service

**Phase:** 5.9 — Background Ingestion Worker

**Branch:** `feat/document-ingestion-worker`

#### Added

- Document processing service.
- Document existence validation.
- Document processing-state validation.
- PDF extraction orchestration.
- Document chunking orchestration.
- Chunk persistence orchestration.
- Successful and failed document status transitions.
- Generic processing error messages.
- Processing outcome logging.
- 12 document processing tests.

#### Changed

- Refactored save_document_chunks() to use flush() instead of commit().
- Established caller-owned transaction management.
- Separated job processing from job delivery.
- Moved processing logic into document_processing_service.py.
- Updated chunk persistence tests.
- Added a test verifying that chunk persistence does not commit independently.

#### Architecture Decisions

- Document processing is independent of the background worker.
- Chunk persistence and READY status updates are committed atomically.
- Failed processing transactions are rolled back.
- Failure status is persisted in a separate transaction.
- Previously committed chunks are preserved when replacement fails.

#### Testing

- Seven document chunk persistence tests.
- Twelve document processing tests.
- 103 total backend tests passing.

**Commit message:**

`feat: implement document processing service with atomic persistence`

---

## Earlier Development Milestones

Exact dates for the following milestones have not been reconstructed.

### Document Chunk Persistence

**Phase:** 5 — Document Ingestion Pipeline

#### Added

- DocumentChunk SQLAlchemy model.
- PostgreSQL document_chunks table.
- Document and patient foreign keys.
- Page and chunk-index metadata.
- Unique document/chunk-index constraint.
- Chunk persistence service.
- Document ownership validation.
- Chunk metadata validation.
- Transactional chunk replacement.
- Persistence tests.

#### Database Migration

`212e6b341cd5_add_document_chunks_table.py`

Migration successfully applied.

#### Testing

90 backend tests passing at the last confirmed run before the document processing milestone.

#### Pull Request

PR #22 merged.

Merge commit:

https://github.com/Duane11003/careflow-ai/commit/f6524aedc9a7b8d774fb11f0aaab46bb90901fe0

### Document Chunking

**Phase:** 5 — Document Ingestion Pipeline

#### Added

- Deterministic word-based chunking.
- Default chunk size of 500 words.
- Default overlap of 50 words.
- Page-aware chunk boundaries.
- Document and patient identifiers.
- Sequential chunk indices.
- Chunking argument validation.
- Chunking tests.

### PDF Text Extraction

**Phase:** 5 — Document Ingestion Pipeline

#### Added

- PDF text extraction using pypdf.
- Page-by-page extraction.
- Original page-number preservation.
- Empty-page filtering.
- Typed extraction results.
- Extraction tests.

### Document Upload and Validation

**Phase:** 5 — Document Ingestion Pipeline

#### Added

- Document SQLAlchemy model.
- Document database migration.
- Authorized PDF upload endpoint.
- Local document storage.
- UUID-based storage filenames.
- File-size validation.
- PDF-signature validation.
- Filename validation.
- Document metadata persistence.
- Initial database-failure cleanup.
- Upload API tests.

### Authentication & Authorization

**Phase:** 4

#### Added

- AWS Cognito authentication.
- Frontend login and logout.
- JWT access token validation.
- RTK Query bearer token integration.
- Cognito group-based roles.
- Role-based permissions.
- Patient-level authorization.
- Protected patient APIs.
- Authorized patient-directory filtering.
- Authentication and authorization tests.

### Healthcare Domain APIs

**Phase:** 3

#### Added

- Patient models and endpoints.
- Medication models and endpoints.
- Appointment models and endpoints.
- Discharge record models and endpoints.
- Synthetic healthcare data.
- Healthcare API tests.

### Database Architecture

**Phase:** 2

#### Added

- PostgreSQL database.
- Docker Compose configuration.
- SQLAlchemy ORM.
- Database session management.
- Alembic migrations.
- Persistent application entities.

### Full-Stack Foundation

**Phase:** 1

#### Added

- React and TypeScript frontend.
- Vite configuration.
- FastAPI backend.
- REST API integration.
- Redux Toolkit configuration.
- RTK Query integration.
- Patient-list interface.
- Loading and error states.
- Basic patient filtering.
