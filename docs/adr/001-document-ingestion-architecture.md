# ADR-001: Document Ingestion Architecture

## Status
Proposed

## Context
CareFlow AI needs to process healthcare documents for patient-scoped RAG.

## Decision
Use asynchronous document ingestion, chunking, PostgreSQL with pgvector, and idempotent retries.

## Rationale
Improve retrieval relevance, API responsiveness, reliability, and cost efficiency.

## Trade-offs
Requires additional background processing infrastructure and more complex retry and state management.