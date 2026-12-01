# RepoLens

AI-Powered Code Review and Repository Intelligence Engine.

## Overview

RepoLens ingests Git repositories, parses source code with Tree-sitter,
runs language-specific static analyzers, and produces reproducible
code-quality reports, pull-request review summaries and historical
quality trends.

## Monorepo layout

repolens/
- backend/   FastAPI app, analysis engine, workers, tests
- frontend/  React + TypeScript SPA
- docker/    Dockerfiles and compose overrides
- docs/      Requirements, acceptance criteria, architecture

## Supported languages (v1)

- Python
- JavaScript
- TypeScript
- Java

## Analysis capabilities

- Duplicate code detection
- Cyclomatic complexity thresholds
- Suspicious pattern detection
- Missing test coverage (heuristic)
- Dependency file analysis
- Commit comparison
- Historical quality trends

## Status

Phase 2 — project setup. Application code not yet implemented.
See docs/01-requirements-analysis.md and docs/02-acceptance-criteria.md.

## Development

Commands will be documented as phases complete.

## License

Proprietary — internal use only.
