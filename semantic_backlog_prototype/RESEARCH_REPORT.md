# Research report: semantic reasoning → deterministic hash → backlog validation

**Version:** 0.1.0 | **Status:** offline synthetic feasibility demonstrated; production integration not authorized.

## Result

62/62 test methods passed, 0 failures, 0 errors, 0 skipped. Final observed runtime: 2.285 seconds on Linux, Python 3.13.5. The exhaustive controlled single-claim matrix tested 432 distinct canonical combinations across 1,296 sentence expressions (three grammar templates per combination), with matching digest within each group and no duplicate digest among the 432 groups. Other tests exercise multi-claim sets, malformed inputs, drift, contradiction, source binding, exact replay and tampering. This generated matrix tests the declared grammar, not an independent real-language corpus. The log is in `test_results.txt` and individual results in `test_results.json`.

Reference inspected: Signal Agent commit [`c58cfb16242ef9ea5ddfcd32f8b70bc189584548`](https://github.com/noblebrendon-cloud/signal_agent/commit/c58cfb16242ef9ea5ddfcd32f8b70bc189584548), “Add governed self-observation intake candidates.” In particular, `signal_agent/analytics/proposal_intake.py` establishes deterministic sorted-key JSON hashing and source/decision/evidence/authorization lineage. The prototype intentionally leaves that original mechanism intact.

## Actual demonstration evidence

| Case | Comparison with baseline | Receipt status | Semantic digest prefix |
|---|---|---|---|
| Original | BASELINE | VALIDATED_EVIDENCE | `54c91e3c680ac7bd` |
| Paraphrase | MATCH | VALIDATED_EVIDENCE | `54c91e3c680ac7bd` |
| Changed phase | CHANGED_MEANING | VALIDATED_EVIDENCE | `88ee6db6b5123969` |
| Opposite modality | CONTRADICTION | VALIDATED_EVIDENCE | `d2f5dd0a8480fdb3` |
| Internal contradiction | HOLD | HOLD | none |
| Unsupported exception | HOLD | HOLD | none |
| Simulated model drift | HOLD | HOLD | none |
| Simulated model variation | MATCH | VALIDATED_EVIDENCE | `54c91e3c680ac7bd` |

The opposite instruction is a valid extracted claim on its own; it contradicts the baseline when compared. `VALIDATED_EVIDENCE` is not agreement with a baseline or approval. A HOLD retains raw evidence, not a semantic identity.

Baseline sorted JSON SHA-256 (original and reversed key order):

`fec7f1c294cdc6f7fb641c93e883042237b72957e4a086ff9a356fa8091243d2`

Paraphrased sorted JSON SHA-256:

`8918196dc59ccf86b9ab6d1b402c059d15012ea6b8058bcde0ed4d7f0ea6a0b6`

Raw source A SHA-256:

`11adb223bb988ce2b577f6649668c021a960b6f62b0f2741dfd7c888e0175da5`

Raw source B SHA-256:

`79d16ea8c8dfbcc2fd0ababf6747ed199ae6c9a43b9003c16be6840a06e35977`

Common semantic SHA-256:

`54c91e3c680ac7bdf84b2453cb6524970d14e8aa388a132406e1d84ba633f8e6`

The original source/receipt hashes remain distinct. `demo_receipts.json` preserves complete raw observations, evidence spans, all hashes, and comparison differences. Policy SHA-256: `e01ade54985c8866918298e0e18e90a80bb66d3ffa0a124bddf5e2304cbb2f7a`.

Exact replay returned `OBSERVED_EVIDENCE`, then `REPLAY_NOOP`. Subprocess runs with three Python hash seeds produced byte-identical full demo output.

## Threat and governance findings

- **Meaning is not bytes:** SHA-256 has no semantic reasoning capacity. The controlled normalization contract defines equivalence before hashing.
- **Meaning is not truth:** two equivalent claims can both be false or unauthorized. Neither semantic matching nor a replayable receipt is approval.
- **Model variability:** simulated model IDs, versions, serialization, claim order and allowed aliases can vary while the canonical claim set stays fixed. Omission, hallucination and modality drift fail closed. No real model was run; real stochastic variability remains untested.
- **Tamper evidence:** pinned receipt digests detect alteration. Replay additionally detects self-resealed inconsistent semantic hashes, authority, policy, implementation identity or evidence spans. An internally coherent forgery with a new digest can pass self-verification; only an independently trusted anchor can establish that the expected receipt was preserved.
- **Provenance:** raw source/model bytes, byte digests, item/revision/run IDs, model/version/prompt-digest labels, evidence spans, schema, policy and module-file digest survive replay. Supplied IDs and prompt digest are not independently authenticated. This is not a signature, trusted timestamp, or runtime attestation.
- **Replay:** current detection is in memory and does not survive restart. It does not prove chronological revision freshness or enforce ordering.

## Decisions and limitations

The experiment uses a manually designed, restricted vocabulary rather than a general model. One item per source, set semantics for repeated claims, and a simple scope/modality contradiction rule are design choices, not adopted Signal Agent policy. Full source coverage is mandatory; unsupported content is held. No temporal reasoning, open-domain paraphrase resolution, numerical or conditional equivalence, implicit inference, multilingual interpretation, or real-world truth verification is claimed. Restricted sorted JSON is not cross-language canonicalization proof. Tests ran in the isolated Linux environment; Windows, other Python versions, integration and real backlog behavior are unverified. Source/module bytes and receipt anchors would require external trust and storage governance in a real system. No production record, repository, deployment, or Content Development V2 priority was modified.

## Recommended future research gate — proposal only

Freeze this prototype as evidence. The smallest next meaningful research step, when explicitly authorized separately from Content Development V2, is to create a blinded, human-labeled synthetic backlog corpus containing paraphrases, non-equivalent near misses, exceptions, contradictions, quantifiers and ambiguous cases. Specify an ontology and hold policy before model evaluation. Keep separate training/development and holdout examples; use independent reviewers, not the model's own judgment as ground truth. Report false MATCH, false CHANGED_MEANING, HOLD rates and disagreements per category, with all original evidence preserved. Only after that should a separately approved offline model adapter be evaluated under repeat runs and pinned model/configuration identity. A minimum candidate gate could require zero observed false MATCH on the critical holdout set and documented treatment of all disagreements; finite zero-error observations do not guarantee zero real-world errors. No semantic hash should replace raw integrity digests, source lineage, independent review, or approval gates.
