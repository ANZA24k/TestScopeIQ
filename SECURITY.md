# Security and trust boundaries

- Per-case policy and evidence are immutable. The sender must match the precommitted role for lock, submit, attest and challenge; only the operator/reviewer can assess.
- `separate_duties: true` requires three distinct nonzero addresses. The live reproducibility fixture sets it to false explicitly.
- JSON duplicate keys, nonfinite constants, unknown fields, bool-as-integer values, invalid scope, duplicate artifact ids, hash/byte mismatches and dangling references are rejected.
- Policy: 14 KB; bundle: 60 KB; 1–8 requirements; 4–16 artifacts; each nonempty content ≤10 KB and total content ≤32 KB. Model JSON ≤16 KB, audit ≤1 KB, challenge ≤1600 bytes; at most two successful assessments per case.
- Invalid model quotations are rejected rather than repaired or joined. A live challenged review was rejected for combining noncontiguous coverage fragments; see `evidence/reassessment-diagnostics.json`.
- Evidence and challenge text are untrusted prompt data. No remote fetching or submitted-code execution occurs, removing an SSRF/code execution surface. Injection defenses reduce risk but cannot make semantic models infallible.
- A validator independently reproduces stable statuses, then audits leader findings against full evidence. Invalid leader quotes fail deterministic normalization. Invalid model responses become UNKNOWN; validator disagreement aborts the transaction.
- Log/report truth and commit membership depend on attestation. Hashes establish integrity after sealing, not origin or completeness. Coverage summaries are accountable claims, not provider-authenticated measurements. Do not use a result as a security certification.
- Hash-linked events bind chain id, contract address, case, actor, sequence, predecessor and data; decision hashes bind canonical outcomes. They are tamper-evident application records, not an independent consensus protocol.
- There is no global maximum number of cases and no application fee; permissionless creation may consume chain resources. Deployment/network fees and limits apply. No admin bypass, upgrade method, withdrawals or asset custody exists in the contract.
- Rejected transactions can be resubmitted by authorized parties; only successful rounds are bounded. Client operators should limit retry attempts and retain failed transaction receipts.

Report issues privately through the repository owner's GitHub contact. Do not submit secrets to public issues or on-chain evidence.
