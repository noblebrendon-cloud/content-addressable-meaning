"""Run the standalone synthetic experiment; only stdout is written."""
import argparse
import json
from fixtures import *
from semantic_backlog import evaluate, compare_backlog, ReplayIndex, stable_hash, POLICY_SHA256, REFERENCE_COMMIT


def run():
    original = source(BASE_TEXT)
    paraphrase = source(PARAPHRASE_TEXT, "r2")
    different = source(BASE_TEXT.replace(b"before review", b"after review"), "r3")
    opposite = source(BASE_TEXT.replace(b"must preserve", b"must not preserve"), "r4")
    contradictory = source(original.raw + opposite.raw, "r5")
    unsupported = source(BASE_TEXT + b"Except when a supervisor disagrees.\n", "r6")
    receipts = {
        "baseline": evaluate(original, model(original)),
        "paraphrase": evaluate(paraphrase, model(paraphrase, [ALIAS_CLAIM], "synthetic-run-2", "mock-b", "v2", True)),
        "changed_phase": evaluate(different, model(different, [dict(BASE_CLAIM, phase="after_review")], "synthetic-run-3")),
        "opposite": evaluate(opposite, model(opposite, [dict(BASE_CLAIM, modality="prohibited")], "synthetic-run-4")),
        "internal_contradiction": evaluate(contradictory, model(contradictory, [BASE_CLAIM, dict(BASE_CLAIM, modality="prohibited")], "synthetic-run-5")),
        "unsupported_exception": evaluate(unsupported, model(unsupported, run_id="synthetic-run-6")),
        "model_drift": evaluate(original, model(original, [dict(BASE_CLAIM, modality="permitted")], "synthetic-run-7")),
        "model_variation": evaluate(original, model(original, [ALIAS_CLAIM], "synthetic-run-8", "mock-b", "v2", True)),
    }
    base = receipts["baseline"]
    comparisons = {k: compare_backlog(base, base["receipt_sha256"], r, r["receipt_sha256"]) for k, r in receipts.items() if k != "baseline"}
    index = ReplayIndex()
    replay = [index.observe(base, base["receipt_sha256"]), index.observe(base, base["receipt_sha256"])]
    raw_record = {"item": "BL-001", "text": BASE_TEXT.decode()}
    reordered = dict(reversed(list(raw_record.items())))
    reworded = dict(raw_record, text=PARAPHRASE_TEXT.decode())
    return {
        "reference_commit": REFERENCE_COMMIT,
        "policy_sha256": POLICY_SHA256,
        "baseline_sorted_json": {"original": stable_hash(raw_record), "reordered": stable_hash(reordered), "paraphrased": stable_hash(reworded)},
        "cases": {k: {"receipt_status": r["body"]["status"], "hold_reason": r["body"]["reason"],
                      "source_sha256": r["body"]["source"]["raw_sha256"], "semantic_sha256": r["body"]["semantic_sha256"],
                      "receipt_sha256": r["receipt_sha256"],
                      "comparison": comparisons[k]["status"] if k in comparisons else "BASELINE"} for k, r in receipts.items()},
        "replay": replay, "comparisons": comparisons, "receipts": receipts,
        "note": "Synthetic observations only. Demo pins are computed locally, not independently trusted production anchors."
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--full", action="store_true", help="include complete receipts and comparison details")
    args = p.parse_args()
    result = run()
    if not args.full:
        del result["receipts"], result["comparisons"]
    print(json.dumps(result, sort_keys=True, indent=2))
