# Evidence format and verification

## Input provenance

`fixtures/policy.json` pins `ANZA24k/TestScopeIQ` at commit `76179644ab6fcfa75ebaef4c25ddbe83a3a007cb`. `examples/limits.py` and `examples/test_limits.py` are actual files from that commit. The fixture exercises inclusive integer boundaries and invalid integer/type inputs; eight pytest cases passed. The original Coverage.py report records four statements and both branches covered.

The `COVERAGE` artifact is a normalized excerpt of that report, including filename, executed lines/branches, summary and SHA-256 of the original `evidence/fixture-coverage.json`. Its bytes intentionally differ from the full report. `scripts/make_fixtures.py` documents the transformation. The exact sealed bundle contains 2440 UTF-8 bytes with SHA-256 `4be6a83c090a2d6cd92133e82696dade7b507c29cea717b41e6f0edb3961b869`; the newline in the archival JSON file is not part of the sealed raw string.

These are real execution records for a small example program. They are not independently provider-signed CI attestations. The live submitter also acts as provenance attestor with role separation explicitly disabled.

## Schemas

Policy fields: `repository`, `commit`, `operator`, `attestor`, `reviewer`, `separate_duties`, `min_line_bps`, `min_branch_bps`, `requirements` (`id`, `criterion`). All are mandatory; extra fields are rejected.

Bundle fields: `repository`, `commit`, `ci`, `coverage`, `artifacts`, `mapping`. CI identifies run/command/exit/passed/failed/skipped and a CI log id. Coverage declares hit/total counts and a report id. Each artifact has `id`, `kind`, `path`, `content`, `sha256`, `bytes`. Mappings must cover exactly all requirements and include source and test references. The input parser rejects duplicate JSON keys and nonfinite numbers.

Semantic finding per requirement: `status` (`MEANINGFUL`, `WEAK`, `UNKNOWN`), bounded `reason`, `quotes` (`artifact_id`, exact `quote`). MEANINGFUL requires all four artifact kinds; WEAK needs test evidence. Quotation membership is checked deterministically, then independently audited semantically. Caller-supplied findings are never accepted.

## Receipts

Canonical JSON uses sorted keys, compact separators and ASCII escaping. SHA-256 binds canonical policy/result objects. Bundle and artifact integrity use exact original UTF-8 bytes, including whitespace. Events contain sequence, actor, chain id, contract address, case id, kind, predecessor hash and data; `event_hash` hashes the object without that field. Assessment data includes policy hash, exact bundle hash, challenge hash, review, result, round and decision hash.

Read `effective_result` for the latest challenge-aware outcome. Historical round 1 remains unchanged after a challenge. Invalid or rejected transactions create no new receipt. Finality and successful consensus are different conditions.

## Verification files

- `tests.txt`: official direct-VM test run with mocked LLM responses.
- `genvm-check.txt`, `typecheck.txt`, `schema-live.json`: static/SDK/type checks and live schema extraction.
- `deployment.json`, `tx-*.json`: addresses and compact original-RPC transaction projections.
- `verified-live.json`: source match, source digest, finalized status/votes and effective outcomes.
- `cases-live.json`, `events-live.json`: finalized contract records.
- `initial-deployment/`: superseded source and initial failures, retained for transparency.

Run the read-only exporter and hash-chain verifier described in DEPLOYMENT.md. Recorded model reasoning and consensus do not guarantee correctness, complete repository coverage or bug-free software.

## Observed final state

The current deployment has five hash-linked events: LOCK, EVIDENCE, ATTEST, ASSESS (VERIFIED), CHALLENGE. Both round-2 attempts were rejected and added no event. The challenge remains pending; the effective outcome is INCONCLUSIVE, not VERIFIED. The eight transaction records include two explicitly expected MAJORITY_DISAGREE outcomes. Successful export means these observed conditions match the manifest, not that rejected assessments succeeded.
