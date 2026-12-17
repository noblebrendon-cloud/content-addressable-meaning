# Semantic Backlog Validation — isolated research prototype v0.1.0

**Disposition:** non-authoritative research evidence only. No production integration, approval, canonical mutation, deployment, or paid model calls. All inputs are synthetic.

## Run offline

Requires Python 3.10+ and the standard library only. Tested on Linux with Python 3.13.5; Windows execution has not been independently verified. Extract this archive into a new folder outside Signal Agent and open a terminal there. No installation or API key is needed.

Run tests:

```powershell
python -B -m unittest -v
```

Run the example:

```powershell
python -B demo.py
```

Print full receipts, original source bytes (base64), and comparisons:

```powershell
python -B demo.py --full
```

These commands write to stdout/stderr only; `-B` prevents bytecode cache creation. The tests spawn Python subprocesses in the prototype folder to test replay across hash seeds. The validator reads its own module file to bind its exact bytes; it never discovers or opens a production repository. Avoid copying the files into an authoritative repository.

## Files

| File | Purpose |
|---|---|
| `semantic_backlog.py` | Controlled semantic parser, independent observation validator, serializer, receipt verifier, comparison, in-memory replay index |
| `fixtures.py` | Independent hand-authored synthetic source and model-output fixtures |
| `demo.py` | Eight example receipts and seven comparisons, plus replay and sorted-JSON baseline |
| `test_semantic_backlog.py` | 62 unittest methods, including generated combination and adversarial cases |
| `test_results.txt` | Actual verbose test log |
| `test_results.json` | Machine-readable test summary and method results |
| `demo_summary.json` | Actual compact demonstration output |
| `demo_receipts.json` | Actual full demonstration evidence, digests and comparisons |
| `RESEARCH_REPORT.md` | Findings, limits, and proposed future acceptance gate |
| `SHA256SUMS.txt` | SHA-256 of all other packaged files, using relative filenames |

## Design reference

Read-only inspection of Signal Agent commit `c58cfb16242ef9ea5ddfcd32f8b70bc189584548`, “Add governed self-observation intake candidates.” Source: https://github.com/noblebrendon-cloud/signal_agent/commit/c58cfb16242ef9ea5ddfcd32f8b70bc189584548

The commit's `signal_agent/analytics/proposal_intake.py` hashes JSON using sorted keys, compact separators and SHA-256. It binds source review artifacts, decision IDs, source report and resolution digests, evidence, and human intake authorization into deterministic candidate identifiers. Existing tests cover deterministic output, exact provenance preservation, and restricted write paths. This prototype reproduces the hashing pattern independently for its restricted JSON profile, then adds a separate semantic layer. It does not import, change, execute, or replace Signal Agent's code or intake authority. The reference commit was inspected through a read-only connector; all execution afterward was local to the standalone prototype.

## Semantic contract

A claim has exactly six fields: `item`, `actor`, `modality`, `action`, `target`, `phase`. The vocabulary and three full-sentence grammar templates are declared in `ALIASES` and `TEMPLATES`. Item IDs use `BL-` plus 3–8 digits; leading zeroes are significant. Each source may describe exactly one item. Source text is printable ASCII plus horizontal tabs and LF/CRLF, one complete supported sentence per nonblank line. Case and horizontal whitespace are ignored **only for meaning**. Every nonblank line must be parsed completely. Unsupported exceptions, conditions, quantifiers, ambiguous prose, and other language are held, not discarded. Exact duplicates and sentence order are insignificant under this stipulated set-of-claims contract; duplicate occurrences remain in evidence. This is not a general language parser.

Modality is `required`, `permitted`, or `prohibited`. For the same item/actor/action/target/phase, a prohibition conflicts with either permission or requirement. Requirement versus permission is a changed meaning when compared as replacements, not an automatically classified contradiction. Different phases are distinct scope labels; temporal entailment and interval overlap are not modeled. Synonyms are deliberately declared equivalences for this toy domain (not universal synonyms).

## Pipeline and verification

1. `Source` preserves original bytes with source ID, revision and backlog ID. SHA-256 of the bytes is independent of normalization.
2. `ModelObservation` preserves a simulated raw JSON proposal, run ID, model ID/version, prompt digest and explicit synthetic kind. No model is loaded or called.
3. `extract()` derives claims and byte-range witnesses independently from the complete raw source. It rejects unsupported source and internal contradictions. `evaluate()` checks the model's source-digest binding, strict schema, and normalized claim-set equality against independent extraction. Invalid candidates become HOLD, with original raw inputs preserved and no semantic hash.
4. Canonical meaning is a schema identifier, policy digest and sorted unique normalized claims. Restricted JSON uses compact sorted keys, ASCII escaping, UTF-8 input, no floats, integers in the safe range, and rejects duplicate JSON keys. This is not RFC 8785 implementation or cross-language conformance.
5. Semantic hash = SHA-256 of `semantic-backlog/meaning/v1` + NUL + canonical meaning bytes. Receipt and policy hashes use different domains; source/model raw hashes are ordinary SHA-256. The receipt binds original base64 data, metadata, evidence offsets, policy digest, exact module file SHA-256 and result. It carries no authority.
6. `verify_receipt(receipt, expected_receipt_sha256)` compares a caller-supplied pinned digest, then recomputes the entire receipt from the embedded exact source and model bytes. A digest stored only beside the receipt is **not** an independently trusted anchor. The fixture/demo pins are self-computed, not authenticated production pins.
7. `compare_backlog(baseline, baseline_pin, candidate, candidate_pin)` requires validated receipts and the same backlog ID. Outputs MATCH, CHANGED_MEANING, CONTRADICTION or HOLD, with claim differences and conflicts. Verification failures raise `ValidationError` rather than returning a match. The caller must choose and authenticate the baseline independently. Comparisons do not establish revision freshness or authoritativeness.
8. `ReplayIndex` tracks source revision bindings and run IDs in memory. Exact replay yields REPLAY_NOOP; changed binding for a reused source revision or changed receipt for a reused run ID raises `ValidationError`. A new run/revision can add evidence without changing the semantic digest. The index is not durable or distributed, and does not reject stale revisions across processes.

### Programmatic example (synthetic only)

```python
from fixtures import source, model, PARAPHRASE_TEXT, ALIAS_CLAIM
from semantic_backlog import evaluate, compare_backlog

s1 = source()
s2 = source(PARAPHRASE_TEXT, revision="r2")
a = evaluate(s1, model(s1))
b = evaluate(s2, model(s2, [ALIAS_CLAIM], run_id="run-2"))
print(compare_backlog(a, a["receipt_sha256"], b, b["receipt_sha256"]))
```

The pins in this example are local demonstrations. Real trust requires an independently controlled anchor, authenticated provenance, and human approval boundaries.

## Integrity check (optional, in PowerShell)

From the extracted folder, this command checks the listed files against the accompanying manifest. The manifest itself is not signed; compare the archive SHA-256 against an independently retained value if authenticity is required.

```powershell
Get-Content -LiteralPath '.\SHA256SUMS.txt' | ForEach-Object {
    $parts = $_ -split '  ', 2
    $actual = (Get-FileHash -LiteralPath $parts[1] -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $parts[0]) { throw "Hash mismatch: $($parts[1])" }
    "OK $($parts[1])"
}
```

## Boundary

Research prototype, not production-ready; no actual model variability experiment, no arbitrary-prose semantics, no signed or trusted timestamped provenance, no persistent replay ledger, no repository or authoritative-record modifications, no Content Development V2 changes. The module-file hash is not runtime attestation, and supplied source/model labels are not authenticated identities. A coherent forgery can generate a different self-consistent receipt, so the external anchor remains indispensable. Do not use a MATCH as permission to replace original content, accept a proposal, execute code, or alter workflow.
