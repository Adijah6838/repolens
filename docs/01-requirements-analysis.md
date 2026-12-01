# RepoLens — Requirements Analysis

## 1. Purpose
RepoLens is an internal developer-tools platform for technical due diligence
and pre-merge quality gating. It ingests Git repositories, performs AST-based
static analysis across Python, JavaScript, TypeScript and Java, and produces
reproducible code-quality reports, pull-request review summaries and
historical quality trends.

## 2. Personas
- **Engineering Lead**: registers repos, reviews dashboards, gates merges.
- **Reviewer**: consumes PR review summaries and file-level findings.
- **Platform Admin**: manages users, access, job queue, retention.
- **Auditor (read-only)**: views historical reports and exported artifacts.

## 3. Scope
### In scope
- Repository registration and Git ingestion (public + token-authenticated).
- Tree-sitter parsing for Python, JavaScript, TypeScript, Java.
- Analyzers: duplication, cyclomatic complexity, suspicious patterns,
  missing tests, dependency-file analysis.
- Commit comparison and finding diffs.
- File-level and repository-level quality reports (JSON/HTML).
- Pull-request review summary generation (rule-based; optional LLM polish).
- Historical quality snapshots and trend view.
- Background analysis jobs with progress/status.
- Downloadable reports.
- Authentication and per-repository authorization.
- Analysis caching keyed by (repo, commit, analyzer version, config hash).
- False-positive marking to suppress known-benign findings.

### Out of scope (v1)
- Executing untrusted code or running the repository's tests.
- Language support beyond the four listed languages.
- Real-time IDE integration.
- Billing / multi-tenant SaaS provisioning.
- Automatic code fixes / auto-commit.

## 4. Functional Requirements
FR-1  Register repositories (URL, default branch, optional credentials).
FR-2  Ingest Git repositories: clone/fetch and enumerate commits/files.
FR-3  Parse supported languages with Tree-sitter; record parse failures.
FR-4  Provide pluggable, language-specific analyzer modules via a registry.
FR-5  Detect duplicated code using token/AST similarity with configurable
      thresholds and minimum block size.
FR-6  Compute cyclomatic complexity per function; flag above threshold.
FR-7  Detect suspicious patterns: eval/exec, hardcoded secrets, bare except,
      SQL string concatenation, disabled TLS verification, debug flags.
FR-8  Identify missing test coverage: source files without corresponding
      test files/test cases (heuristic mapping, configurable patterns).
FR-9  Analyze dependency files (requirements.txt, pyproject.toml,
      package.json, pom.xml, build.gradle) for unpinned/duplicate/
      deprecated entries.
FR-10 Compare two commits: added/removed/changed findings and metrics delta.
FR-11 Generate file-level quality reports (metrics + findings + severity).
FR-12 Generate PR review summaries from a findings diff.
FR-13 Persist per-commit quality snapshots; expose trend data over time.
FR-14 Execute analysis as background jobs with status/progress and retries.
FR-15 Produce downloadable reports (JSON and standalone HTML).

## 5. Non-Functional Requirements
NFR-1 Performance: 10,000-file repo analyzed in minutes; unchanged files/
      commits served from cache; streaming reads; bounded memory.
NFR-2 Scalability: queue-backed workers; stateless API; horizontal scale.
NFR-3 Reliability: malformed files are isolated — logged, marked
      "unparseable", analysis continues; a run never crashes on bad input.
NFR-4 Security: authN + authZ; per-repo access control; secrets redacted
      in findings and logs; no execution of repository code; Git operations
      run with least privilege; credentials encrypted at rest.
NFR-5 Maintainability: typed code (Python type hints, TypeScript strict);
      analyzer interface + registry; single responsibility per module.
NFR-6 Observability: structured logs; job metrics; per-analyzer timing.
NFR-7 Reproducibility: analyzer versions + config hash recorded with every
      report so identical inputs yield identical outputs.
NFR-8 Usability: responsive React UI; severity classification
      (critical/high/medium/low/info); accessible contrast.

## 6. Constraints & Assumptions
- Python 3.11+, Node 20+, PostgreSQL 15+, Docker available locally.
- Tree-sitter grammars installed per supported language.
- Repositories are cloned into an isolated workspace directory.
- LLM integration is optional and disabled by default (no outbound calls
  unless explicitly configured).
- Single-tenant deployment for v1.

## 7. Key Risks
- Large repositories exhausting disk/memory → mitigation: shallow clone
  option, streaming, size limits, caching.
- Tree-sitter grammar/version drift breaking parses → mitigation: pin
  versions, parser smoke tests per language.
- False positives eroding trust → mitigation: configurable rules,
  false-positive marking, severity tuning.
- Credential leakage → mitigation: encrypted storage, redaction, no
  credentials in logs.

## 8. Success Metrics / Acceptance Criteria
- Supported files are parsed and analyzed; parse failures are reported,
  not fatal.
- All configured problem classes (FR-5..FR-9) are detectable on fixture
  repositories.
- Reports are reproducible for the same commit + config.
- Commit comparison correctly diffs findings.
- Quality history persists and renders as a trend.
- Malformed fixtures do not crash a run.
- Automated tests cover analyzers, API endpoints and report generation.
- Duplicate analysis of an unchanged commit is served from cache.

## 9. High-Level Architecture (initial)
- **Frontend**: React + TypeScript SPA (repo management, explorer,
  dashboard, findings, commit compare, history, downloads).
- **API**: FastAPI — auth, repos, analysis jobs, findings, reports.
- **Worker**: Python background worker consuming a job queue, running the
  analysis pipeline (git → parse → analyzers → persist → snapshot).
- **Analysis Engine**: Tree-sitter parsers + analyzer registry
  (duplication, complexity, patterns, tests, dependencies).
- **Data**: PostgreSQL — users, repos, commits, files, findings, metrics,
  snapshots, jobs, cache entries, false-positive marks.
- **Infra**: Docker + docker-compose (api, worker, db, frontend).