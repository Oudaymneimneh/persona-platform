# Architecture Decision Records (ADRs)

This directory contains Architecture Decision Records for Marcus AI Unified. ADRs document significant architectural decisions made during the project, including the context, options considered, and rationale.

## What is an ADR?

An Architecture Decision Record (ADR) captures an important architectural decision made along with its context and consequences. ADRs are particularly useful for:

- **Onboarding**: Help new team members understand why things are the way they are
- **Decision Making**: Provide a structured way to evaluate and record technical decisions
- **Historical Context**: Document the reasoning behind decisions for future reference
- **Avoiding Rework**: Prevent revisiting already-decided questions

## ADR Format

Each ADR follows this structure:

1. **Title**: Short descriptive title
2. **Status**: Proposed, Accepted, Deprecated, Superseded
3. **Context**: The issue motivating this decision
4. **Decision**: The change we're proposing or have agreed to
5. **Consequences**: The results of this decision (positive and negative)
6. **Alternatives Considered**: Other options we evaluated

## ADR Index

| # | Title | Status | Date |
|---|-------|--------|------|
| [001](001-use-gpt4-for-generation.md) | Use GPT-4 for Response Generation | Accepted | 2025-10-27 |
| [002](002-hybrid-rag-architecture.md) | Implement Hybrid RAG Architecture | Accepted | 2025-10-27 |
| [003](003-postgresql-chromadb-storage.md) | Use PostgreSQL + ChromaDB for Data Storage | Accepted | 2025-10-27 |
| [004](004-jwt-authentication.md) | Implement JWT-Based Authentication | Accepted | 2025-10-27 |
| [005](005-personality-modeling-framework.md) | Use Big Five + HEXACO for Personality Modeling | Accepted | 2025-10-27 |

## How to Create a New ADR

1. Copy the template from `000-template.md`
2. Number it sequentially (e.g., `006-your-decision.md`)
3. Fill out all sections
4. Submit for review
5. Update this README with the new entry
6. Change status to "Accepted" once approved

## ADR Lifecycle

- **Proposed**: Under discussion, not yet implemented
- **Accepted**: Approved and being implemented or already implemented
- **Deprecated**: No longer relevant but kept for historical context
- **Superseded**: Replaced by a newer ADR (link to the new ADR)

---

**Last Updated:** October 27, 2025


