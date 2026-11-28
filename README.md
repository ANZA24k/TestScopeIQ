# TestScopeIQ

**Software test coverage and requirement verification through GenLayer validator consensus.**

TestScopeIQ is a standalone Intelligent Contract for reviewers who need to distinguish meaningful tests from a green CI badge or high line coverage. It binds acceptance criteria to a repository and full commit, seals exact source/test/log/report bytes, and records independently validated, quotation-grounded assessments.

[Live contract](https://explorer-studio.genlayer.com/address/0x6bD7021a3F24e29bF3e8177219f9A5BCd62ecF31) · [Deployment](DEPLOYMENT.md) · [Evidence](EVIDENCE.md) · [Security](SECURITY.md) · [Submission](SUBMISSION.md)

## Recorded validation status

43 direct-VM tests pass; GenVM lint, SDK validation, typecheck and live schema extraction pass. Deployed source bytes match this repository. The initial semantic assessment finalized **VERIFIED** with full validator consensus. A reviewer challenge then finalized successfully. Both challenged reassessment attempts were rejected by consensus; no second receipt exists. The current effective result is **INCONCLUSIVE**, with `challenge_pending: true` and one successful assessment round. The full live lifecycle is therefore **not fully finalized**. See [deployment evidence](DEPLOYMENT.md); no validation rule was relaxed and no further retry was attempted.

## Workflow

1. `lock_requirements(case_id, policy_json)` locks repository, 40-character commit, operator/attestor/reviewer addresses, integer coverage thresholds and 1–8 acceptance criteria.
2. `submit_evidence(case_id, bundle_json, sha256, byte_length)` seals exact UTF-8 bundle bytes. Each inline artifact has its own SHA-256 and byte count; all source/test mappings and log/report references are checked.
3. `attest_evidence(case_id, sha256)` requires the precommitted provenance attestor to acknowledge those exact bytes before the first assessment.
4. `assess(case_id)` applies deterministic CI and coverage gates, then independent leader and validator semantic reviews. Validators re-run the task, compare every requirement status and audit the proposed quotes and findings against the full evidence.
5. `challenge(case_id, reason)` allows the precommitted reviewer one challenge after round 1. The effective result becomes INCONCLUSIVE until round 2; the second assessment includes the reason, retains the same locked evidence, and cannot erase round 1.

New or corrected evidence requires a new case. Each case has at most two successful assessments. Rejected network transactions do not create receipts or consume a successful assessment round.

## Decision rules

| Outcome | Meaning |
| --- | --- |
| VERIFIED | Attested evidence, fully passing/non-skipped CI, both thresholds met, every requirement meaningfully tested |
| PARTIAL | Gates pass, at least one requirement meaningfully tested and at least one affirmatively weak, no unknowns |
| INSUFFICIENT | Attested deterministic gate failure, or all requirements affirmatively weak |
| INCONCLUSIVE | No attestation, any unknown semantic finding, malformed/unavailable model evidence, or pending challenge |

An attested deterministic failure takes precedence over semantic uncertainty. Numeric gates use exact integer cross-products in basis points (10000 = 100%); floats and booleans are rejected for numeric inputs. Zero denominators, zero passed tests and any skipped tests fail conservatively. VERIFIED is scoped to the submitted, attested snapshot and does not mean bug-free software.

## What GenLayer adds

CI success and coverage are necessary but do not establish requirement coverage. GenLayer's real `gl.vm.run_nondet_unsafe` execution asks independent validators to judge behavioral assertions, boundary/error paths, mock bypasses, execution linkage and contradictions. The custom validator checks matching stable statuses, then independently audits the leader's interpretation. MEANINGFUL requires exact source, test, CI and coverage quotations. Exact substring checks supplement semantic review; they do not replace it.

All prompt content is untrusted data. The contract executes no submitted code, follows no URLs, and accepts no caller-supplied verdict. LLM unavailability or invalid output produces UNKNOWN. Validator disagreement rejects the transaction; it is never a successful verification.

## Reproduce

Python 3.12+ and Node 20+:

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
genvm-lint check contracts/test_scope_iq.py
npm ci
npm run schema
npm run verify:live
python scripts/verify_chain.py evidence/events-live.json
```

The local suite uses the official GenLayer direct VM, storage serialization and mocked LLM outputs. It explicitly invokes validator execution and disagreement paths; it is separate from the live multi-validator evidence. See `evidence/tests.txt` for the recorded run.

`examples/` contains the actual commit-pinned source/test fixture. To generate fresh evidence for your own case:

```sh
PYTHONPATH=examples coverage run --branch --source=limits -m pytest -p no:gltest examples -q > evidence/fixture-ci.txt
coverage json -o evidence/fixture-coverage.json
python scripts/make_fixtures.py
```

The generator uses the current git HEAD and a normalized coverage excerpt with the original report hash; run against a clean committed fixture, change role addresses and case id, and retain the raw report. It does not upload, sign or submit transactions. Archived `fixtures/` preserve the exact live evidence and should not be regenerated when verifying the existing deployment.

## Trust and limits

The provenance attestor verifies source/test paths belong to the pinned commit, CI ran that snapshot and the supplied log/report accurately represent the run. The contract verifies hashes and scope identifiers but does not cryptographically authenticate GitHub, CI providers or signatures embedded in logs. Supplied numerical summaries are attested claims; semantic validators compare them with raw evidence. A dishonest attestor and fabricated but consistent evidence can deceive it. Use three distinct accounts with `separate_duties: true` for organizational use.

The live example uses one Studio built-in account in all three roles with separation explicitly disabled. It proves contract execution, not organizational independence. Consensus validators remain independent of those application roles. Public-chain submissions are public; never include credentials or proprietary code without authorization. Large repositories must supply bounded, adequate excerpts; missing context must remain INCONCLUSIVE.

No escrow, payments, production deployment changes, external oracle or off-chain verdict server. Studio is the interaction interface; a separate website is not required for this standalone contract.

## References

- [GenLayer Intelligent Contracts](https://docs.genlayer.com/developers/intelligent-contracts/introduction)
- [Independent verification and Equivalence Principle](https://docs.genlayer.com/developers/intelligent-contracts/equivalence-principle)
- [GenLayer SDK](https://sdk.genlayer.com/)

MIT licensed. See [LICENSE](LICENSE).
