# RepoLens Architecture

## 1. System Overview
RepoLens is a polyglot monorepo consisting of a React SPA, a FastAPI backend, and a Tree-sitter-based analysis engine. It relies on PostgreSQL for data persistence and uses background tasks for asynchronous code analysis.

## 2. Directory Structure
- `backend/`: FastAPI application, analysis engine, workers.
- `frontend/`: React + TypeScript SPA (Vite).
- `docker/`: Docker configuration and database init scripts.
- `docs/`: Requirements, acceptance criteria, architecture, API reference.

## 3. Backend Layers
The backend follows a layered architecture to separate concerns:
- **API (`app/api/`)**: Handles HTTP requests, validates inputs (via Pydantic), and returns responses.
- **Services (`app/services/`)**: Handles external interactions (Git cloning).
- **Analysis (`app/analysis/`)**: The core static analysis engine. Uses Tree-sitter to parse ASTs and applies rules.
- **Models (`app/models/`)**: SQLAlchemy ORM definitions for PostgreSQL.
- **Database (`app/db/`)**: Session management and migrations (Alembic).

## 4. Background Processing
Since cloning and analyzing large repositories takes time, RepoLens uses FastAPI's `BackgroundTasks`. When a repository is registered, a job is created in the `analysis_jobs` table, and the API returns immediately. The background task clones the repo, runs the analyzers, saves the findings, and updates the job status.

## 5. Analysis Engine
The engine walks the repository directory. For each supported file (`.py`, `.js`, `.ts`, `.java`), it:
1. Runs the **Pattern Scanner** (Regex-based) for quick checks like `eval()`.
2. Parses the file into an **Abstract Syntax Tree (AST)** using Tree-sitter.
3. Runs the **Complexity Analyzer** (counts branches in functions).
4. Runs the **Duplicate Detector** (hashes normalized function code).

## 6. Security
- **Authentication**: JWT tokens signed with a `SECRET_KEY`.
- **Authorization**: Users can only access repositories they own.
- **Rate Limiting**: The `/login` endpoint is limited to 5 requests per minute per IP to prevent brute-force attacks.
- **Headers**: Security headers (HSTS, X-Frame-Options, etc.) are added via middleware.
