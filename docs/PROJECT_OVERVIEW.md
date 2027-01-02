
# CareFlow AI — Project Overview

## About

CareFlow AI is a full-stack, AI-powered healthcare care-coordination dashboard.

The application manages synthetic patient information, medications, appointments, discharge records, and clinical documents.

It will use retrieval-augmented generation (RAG), LLM tool calling, MCP, and multi-agent orchestration to help authorized healthcare professionals understand patient discharge readiness and follow-up requirements.

## Project Goals

Build a production-oriented portfolio project demonstrating skills relevant to a Senior Frontend Engineer transitioning into AI Engineering / AI Frontend Engineering.

The project should demonstrate:

- Advanced frontend engineering.
- Full-stack application architecture.
- State management.
- REST API development.
- Relational database design.
- Authentication and authorization.
- Asynchronous background processing.
- Document ingestion pipelines.
- Retrieval-augmented generation.
- LLM tool calling.
- Model Context Protocol (MCP).
- Multi-agent orchestration.
- AI reliability and evaluation.
- Cloud infrastructure and deployment.
- Automated testing and CI/CD.
- System design and architectural trade-offs.

The project should demonstrate more than basic LLM API integration.

## Technology Stack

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
| Authorization | RBAC, Cognito groups, patient-level assignments |
| PDF processing | pypdf |
| Background processing | Python worker with PostgreSQL polling |
| Embeddings (planned) | OpenAI text-embedding-3-small |
| Vector storage (planned) | PostgreSQL with pgvector |
| LLM orchestration (planned) | OpenAI SDK / Agents SDK |
| Tool integration (planned) | Function calling, MCP |
| Message queue (future consideration) | Amazon SQS |
| Document storage (planned) | Amazon S3 |
| Cloud infrastructure (planned) | AWS |
| CI/CD (planned) | GitHub Actions |
| Styling (planned) | Tailwind CSS |

## Application Roles

- `clinician`
- `care_coordinator`
- `pharmacist`
- `admin`

Application permissions are determined by backend role-based authorization and patient-level assignments.

### Document Upload Permissions

| Role | Can upload documents |
|---|---|
| Clinician | Yes |
| Care coordinator | Yes |
| Pharmacist | No |
| Admin | No, not automatically |

Patient-level authorization must be checked independently of role permissions.

## Data and Security

- Use synthetic healthcare data exclusively.
- Do not store or process real patient PHI.
- Enforce authorization on the backend.
- Restrict access to authorized patients.
- Prevent unauthorized access through AI tools and retrieval.
- Never expose privileged credentials to the frontend.
- Avoid sensitive information in logs and error messages.

## Repository

https://github.com/Duane11003/careflow-ai

## Documentation

- [Current Project Status](PROJECT_STATUS.md)
- [Development Roadmap](ROADMAP.md)
- [System Architecture](ARCHITECTURE.md)
- [Development Guide](DEVELOPMENT_GUIDE.md)
- [Changelog](CHANGELOG.md)
