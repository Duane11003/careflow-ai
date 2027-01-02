
# CareFlow AI — Development Guide

## 1. Development Philosophy

CareFlow AI is a hands-on learning and portfolio project.

The objective is to develop practical engineering skills and architectural understanding, not simply generate a completed application.

### Development Preferences

- Work incrementally.
- Implement one focused engineering responsibility at a time.
- Prioritize understanding over implementation speed.
- Explain significant architectural decisions.
- Discuss system-design trade-offs.
- Avoid unnecessary complexity.
- Prioritize functionality and architecture before extensive UI styling.
- Maintain meaningful commit points.
- Maintain focused pull requests.
- Keep technical explanations concise.

### AI-Assisted Development

The developer should implement most application logic.

ChatGPT should:

- Explain the current task.
- Explain relevant concepts.
- Identify requirements.
- Provide implementation guidance.
- Review the developer's code.
- Identify bugs and architectural concerns.
- Recommend improvements.
- Explain why improvements are necessary.

Do not generate entire feature implementations unless explicitly requested.

Complete, paste-ready code is acceptable for:

- Test files.
- Repetitive UI markup.
- Utility algorithms when requested.
- Configuration files when requested.
- Documentation.

---

## 2. Coding Standards

### Python

- Use descriptive function and variable names.
- Use type annotations.
- Prefer f-strings where appropriate.
- Follow existing repository conventions.
- Keep functions focused on a single responsibility.
- Avoid unnecessary abstractions.
- Use context managers for resource lifecycle management.
- Handle exceptions at appropriate architectural boundaries.
- Avoid globally disabling lint rules.
- Avoid exposing sensitive information in logs and error messages.

### TypeScript and React

- Use explicit types where appropriate.
- Avoid unnecessary use of `any`.
- Separate reusable components from application-specific logic.
- Keep components focused.
- Use RTK Query for API-related server state.
- Avoid unnecessary duplication of state.
- Handle loading, error, and empty states.
- Preserve existing frontend architectural conventions.

### Backend Services

- Keep reusable business logic independent of HTTP request handling.
- Separate persistence from business orchestration.
- Define transaction ownership explicitly.
- Avoid independent commits within lower-level services when operations belong to a larger transaction.
- Validate inputs at appropriate boundaries.

### Security

- Use synthetic healthcare data only.
- Enforce authorization on the backend.
- Preserve patient-level authorization boundaries.
- Never commit secrets or privileged credentials.
- Avoid exposing sensitive data through logs or error messages.

---

## 3. Git Workflow

### Starting a Feature

1. Start from the latest main branch.
2. Create a focused feature branch.
3. Identify the next architectural responsibility.
4. Implement the feature incrementally.
5. Review the implementation.
6. Add or update tests.
7. Run the full backend test suite.
8. Identify a natural commit point.
9. Update project documentation.
10. Commit implementation, tests, and documentation together.

Continue development on the same feature branch when additional commits belong to the same feature.

Create a new branch when beginning a separate feature or architectural responsibility that warrants its own pull request.

### Branch Naming

Use descriptive feature branch names.

Examples:

```text
feat/document-ingestion-worker
feat/user-provisioning
feat/vector-embeddings
feat/patient-rag-retrieval
```

### Commit Messages

Use concise, descriptive commit messages.

Examples:

```text
feat: implement document processing service
refactor: move transaction ownership to processing service
test: add document processing failure scenarios
fix: preserve existing chunks during processing failures
docs: reorganize project documentation
```

### Pull Requests

- Keep pull requests focused.
- Review changes before merging.
- Confirm relevant tests pass.
- Merge completed features into main.
- Do not wait until a pull request is merged to update project status.

---

## 4. Standard Commit Workflow

At every commit point, ChatGPT should provide:

1. A concise recap of completed work, preferably four bullets.
2. A descriptive Git commit message.
3. A complete updated `PROJECT_STATUS.md`.
4. A new `CHANGELOG.md` entry.
5. Updates to other documentation only when necessary.

The developer is responsible for reviewing and committing these changes.

Do not advance to the next implementation task until the current work has been reviewed and relevant tests pass.

---

## 5. Documentation Responsibilities

### PROJECT_STATUS.md

The current state of application development.

Contains:

- Last updated date.
- Current phase.
- Current milestone.
- Working branch.
- Confirmed test count.
- Current implementation progress.
- Immediate next task.
- Relevant blockers and limitations.
- Links to other project documentation.

Update with every commit.

Keep concise, preferably under 100 lines.

### PROJECT_OVERVIEW.md

Contains:

- Project purpose.
- Portfolio objectives.
- Technology stack.
- Application roles.
- High-level security requirements.

Update when the project's purpose, scope, or technology stack changes.

### ROADMAP.md

Contains:

- Development phases.
- Completed features.
- Planned features.
- Implementation priorities.
- Feature requirements.

Update when milestones are completed or the development plan changes.

### ARCHITECTURE.md

Contains:

- System architecture.
- Component responsibilities.
- Service interfaces.
- Database design.
- Transaction boundaries.
- Authorization architecture.
- Architectural principles.
- Relevant implementation limitations.

Update when architectural decisions or implemented component responsibilities change.

### CHANGELOG.md

Contains a chronological history of meaningful development changes.

Each entry should include:

- Date.
- Feature or milestone.
- Summary of changes.
- Confirmed test count when applicable.
- Associated commit message.

Update with every meaningful commit.

### Architecture Decision Records

Located in:

`docs/adr/`

ADRs document significant architectural decisions, including:

- Context.
- Decision.
- Alternatives considered.
- Consequences.
- Decision status.

Update or create ADRs when significant architectural decisions are made.

---

## 6. Testing Workflow

### Testing Expectations

- Add tests for meaningful functionality.
- Cover successful and unsuccessful scenarios.
- Cover authorization boundaries.
- Cover invalid inputs.
- Cover database failures where relevant.
- Verify transaction behavior.
- Test external integrations appropriately.
- Run the full backend suite before committing.

### Test Design

Use existing fixtures and repository conventions.

Prefer real business logic and database operations when testing persistence and service behavior.

Mock external dependencies when necessary to isolate behavior.

Use PostgreSQL-backed integration tests for database-specific features such as row-level locking and concurrent claims.

Do not assume SQLite verifies PostgreSQL-specific behavior.

### Confirmed Test Results

Only record test counts that the developer or an actual test execution has confirmed.

Do not mark unexecuted tests as passing.

---

## 7. Useful Development Commands

### Start Local Infrastructure

From the directory containing the Docker Compose configuration:

```bash
docker compose up -d
```

### Start FastAPI

From the backend directory:

```bash
uv run uvicorn app.main:app --reload
```

### Run Backend Tests

```bash
uv run pytest
```

Verbose output:

```bash
uv run pytest -v
```

### Run a Specific Test File

```bash
uv run pytest tests/test_document_processing_service.py -v
```

### Check Database Migration Status

```bash
uv run alembic current
```

### Apply Database Migrations

```bash
uv run alembic upgrade head
```

### Run Frontend

From the frontend directory:

```bash
npm run dev
```

### Review Git Changes

```bash
git status
git diff
git diff --staged
```

---

## 8. Instructions for Future ChatGPT Sessions

When continuing CareFlow AI development:

1. Read `docs/PROJECT_STATUS.md` first.
2. Read `docs/DEVELOPMENT_GUIDE.md`.
3. Consult `docs/ARCHITECTURE.md` for relevant architectural decisions.
4. Consult `docs/ROADMAP.md` for upcoming phases and requirements.
5. Inspect relevant current GitHub source files before proposing implementation changes.
6. Confirm the active working branch.
7. Do not assume planned components have been implemented.
8. Preserve existing architectural decisions unless there is a clear reason to change them.
9. Give the developer one focused coding task at a time.
10. Allow the developer to implement application logic.
11. Review the implementation before proceeding.
12. Explain significant architectural and system-design trade-offs.
13. Keep explanations concise.
14. Provide paste-ready code when explicitly requested.
15. Provide complete test files when requested.
16. Identify natural commit points.
17. Follow the standard commit workflow.
18. Keep project documentation synchronized.
19. Do not introduce unnecessary architectural complexity.
20. Preserve previously established project requirements.

### Important Long-Term Requirements

Do not lose track of the following:

- Administrator-managed Cognito user provisioning.
- Patient-level authorization.
- PostgreSQL with pgvector.
- RAG with document and page citations.
- LLM tool calling.
- MCP integration.
- MCP Code Mode experimentation.
- Multi-agent orchestration.
- Streaming AI responses.
- Prompt caching.
- AI evaluation and observability.
- AWS deployment.
- GitHub Actions CI/CD.

### Learning Objective

Guide the developer toward stronger full-stack architecture, AI engineering, and system-design capabilities.

The developer should understand not only how to implement functionality, but why particular architectural decisions are appropriate.
