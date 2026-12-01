# RepoLens — Acceptance Criteria

Each criterion is pass/fail and must be demonstrable on the fixture
repositories (created in Phase 8) unless stated otherwise.

## AC-1  Repository Registration
- A user can register a public Git URL and see it in their repository list.
- Invalid URLs and unreachable hosts are rejected with a clear error.
- Registered repositories are isolated per user (user A cannot access user B).

## AC-2  Git Ingestion
- Cloning a small (<200 files) repo succeeds.
- Commit history is enumerated and the latest commit is marked as analyzed.
- A repo with a single commit produces a valid first snapshot.

## AC-3  Language Parsing
- Python, JavaScript, TypeScript and Java files are parsed via Tree-sitter.
- A file with invalid syntax is recorded as "unparseable" and does NOT
  abort the run.
- Parse coverage statistics per language are reported.

## AC-4  Analyzer Registry
- New analyzers can be registered without editing the pipeline code.
- Each analyzer declares its language support and version.
- Analyzer version is stored with every finding.

## AC-5  Duplicate Code Detection
- The duplicated-function fixture yields a finding with both file paths
  and a similarity score.
- Duplicate threshold and minimum block size are configurable.
- Identical code in a single file is also detected (self-duplication).

## AC-6  Cyclomatic Complexity
- Functions exceeding the configured threshold are flagged.
- Reported complexity matches a hand-computed value for a known fixture
  (within the documented counting rule).
- Nested conditionals increase the count correctly.

## AC-7  Suspicious Patterns
- `eval`/`exec`, hardcoded secrets, bare `except:`, SQL string
  concatenation, disabled TLS verification and debug flags are all
  detectable on fixtures.
- Secrets are redacted in the stored finding (value replaced with `***`).

## AC-8  Missing Test Coverage (heuristic)
- Source files with no matching test file are flagged as "no tests".
- Source files with a matching test file are NOT flagged.
- Test-mapping patterns are configurable.

## AC-9  Dependency Analysis
- Unpinned entries in requirements.txt are detected.
- Duplicate dependencies (same package, multiple versions) are detected.
- Unsupported/unknown dependency file formats are skipped gracefully.

## AC-10 Commit Comparison
- Comparing two commits returns added, removed and unchanged findings.
- Metrics delta (complexity, duplication count) is computed correctly.
- Comparing a commit with itself yields an empty diff.

## AC-11 File-Level Reports
- Each report lists metrics + findings with severity.
- Report JSON is stable (deterministic ordering) for identical input.
- Report can be viewed in the UI and downloaded.

## AC-12 PR Review Summaries
- Given a commit-diff, a summary lists findings by severity and file.
- Summary is generated for an empty diff without errors.
- (Optional LLM) If LLM is disabled, rule-based summary is used.

## AC-13 Historical Trend
- Multiple analyses of the same repo produce ordered snapshots.
- Trend endpoint returns one data point per analyzed commit.
- Deleting a snapshot does not corrupt the trend sequence.

## AC-14 Background Jobs
- Analysis runs asynchronously; API returns a job id immediately.
- Job status transitions: queued → running → succeeded/failed.
- A failed job records an error message and does not crash the worker.

## AC-15 Downloadable Reports
- JSON report downloads with correct `Content-Disposition` header.
- Standalone HTML report opens in a browser with no external deps.
- Report includes analyzer versions + config hash (reproducibility).

## AC-16 Caching
- Re-analyzing the same commit + config hits the cache (no re-parse).
- Changing the config hash invalidates the cache.
- Cache hit/miss is recorded in logs.

## AC-17 Security
- Secrets never appear in API responses or logs (spot-check).
- Unauthorized access to another user's repo returns 403/404.
- Git credentials are never returned by any endpoint.

## AC-18 Non-Functional
- Malformed-file fixture does not crash a full analysis run.
- 1,000-file fixture completes within a documented time budget.
- All automated tests pass in CI-like local run.
