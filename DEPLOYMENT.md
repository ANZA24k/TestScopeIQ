# Deployment and operation

Target: GenLayer **Studionet**, chain id **61999**, RPC `https://studio.genlayer.com/api`.

Current contract: [0x6bD7021a3F24e29bF3e8177219f9A5BCd62ecF31](https://explorer-studio.genlayer.com/address/0x6bD7021a3F24e29bF3e8177219f9A5BCd62ecF31).

## Reproduce with Studio

1. Open [GenLayer Studio](https://studio.genlayer.com/contracts) and import `contracts/test_scope_iq.py` without changing the runner header. Studio may display the imported final source as `test_scope_iq_final.py`; its bytes are checked against the repository source by the exporter.
2. Use Studio's built-in account. Choose **Normal (Full Consensus)** and deploy with no constructor arguments. Wait for FINALIZED and majority agreement; an accepted address alone is not full validation.
3. Set addresses in a policy matching `fixtures/policy.json`, pin a full source commit, and lock a unique case id. Use three distinct accounts and `separate_duties: true` for organizational separation.
4. Build the evidence from the pinned snapshot and real CI run. Preserve exact UTF-8 content, hashes, byte lengths, source/test requirement mappings, and original reports. `fixtures/calls.json` archives the live call arguments in order.
5. Submit evidence from the operator, attest its exact hash from the attestor, then assess. The declared role accounts must match transaction senders.
6. The reviewer may challenge once after a successful first assessment. While pending, use `effective_result`, which returns INCONCLUSIVE. Execute the second assessment; preserve both receipts.
7. Export finalized state and transaction votes. Do not label an assessment successful solely because its transaction is FINALIZED: MAJORITY_DISAGREE finalizes a rejection and must produce no assessment receipt.

## Read-only verification

```sh
npm ci
npm run verify:live
python scripts/verify_chain.py evidence/events-live.json
```

The verifier retrieves deployed source and requires exact equality, checks transaction finality, full-consensus mode, successful leader execution and each expected consensus result, then exports finalized cases/receipts/events. It checks the event head again after export to detect concurrent changes. It never signs or submits transactions and contains no private key.

The deployment account is `0xcD72fA5B6A496d84B4A10bCFF31D3B7c12346a9e`. The live fixture explicitly uses this one account for all three application roles, with separation disabled. This is a real local execution fixture, not evidence about a production customer repository.

## Earlier deployment

The initial instance [0x8F256CF66E79Ccf9F332eD97E359E516924Ff433](https://explorer-studio.genlayer.com/address/0x8F256CF66E79Ccf9F332eD97E359E516924Ff433) and its source/evidence are archived under `evidence/initial-deployment/`. Its two semantic review transactions were rejected by validator consensus and did not create a receipt. The current source adds bounded diagnostic logging and requests concise semantic responses; it retains the same deterministic gates, quotation rules, independent status comparison and grounding audit.

The initial leader output was UNKNOWN. One initial leader consumed the model's recorded 4000 output-token budget; this suggests an output-limit issue but does not establish the precise cause of every rejected attempt. Diagnostics in the current version distinguish model exceptions from review normalization errors. These messages include submitted evidence, which is already public on-chain; use no secrets.

The first review on the current deployment finalized VERIFIED. The first challenged reassessment was rejected: a model combined noncontiguous coverage fragments into a purported exact quote. The strict substring check rejected it. A single unchanged retry is recorded separately; this is not a source or validation-rule change. See the final RPC export for its outcome.

## Final live status

The first semantic receipt is **VERIFIED**. The reviewer challenge is finalized, but both round-2 attempts reached FINALIZED / MAJORITY_DISAGREE and wrote no receipt. Current effective result: **INCONCLUSIVE**, round **1**, challenge pending **true**. Reassessment remains unresolved; this is not a fully finalized challenge lifecycle. Local lifecycle tests cover successful round 2 independently with explicit mocked LLM responses. No further live retry was attempted after the bounded retry.
