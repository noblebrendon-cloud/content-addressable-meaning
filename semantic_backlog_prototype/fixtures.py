"""Hand-authored synthetic sources and independent simulated model responses."""
import json
from semantic_backlog import ModelObservation, Source, MODEL_SCHEMA, raw_sha256

PROMPT = b"Synthetic model contract v1: propose every explicit controlled-language claim, bound to the source SHA-256. No inference or authorization."
BASE_TEXT = b"For BL-001, the operator must preserve the source report before review.\n"
PARAPHRASE_TEXT = b"Prior to review, for BL-001, the human operator is required to retain the original report.\r\n"
SECOND_TEXT = b"For BL-001, the reviewer must verify the review evidence after review.\n"
SECOND_PARAPHRASE = b"The reviewer is required to check the review evidence bundle following review for BL-001.\n"
BASE_CLAIM = {"item": "BL-001", "actor": "operator", "modality": "required", "action": "preserve",
              "target": "source_report", "phase": "before_review"}
ALIAS_CLAIM = {"phase": "prior to review", "target": "the original report", "action": "retain",
               "modality": "is required to", "actor": "the human operator", "item": "bl-001"}
SECOND_CLAIM = {"item": "BL-001", "actor": "reviewer", "modality": "required", "action": "verify",
                "target": "review_evidence", "phase": "after_review"}


def source(raw=BASE_TEXT, revision="r1", item="BL-001", source_id="synthetic-backlog-source"):
    return Source(source_id, revision, item, raw)


def model(s, claims=None, run_id="synthetic-run-1", model_id="mock-a", version="v1", reverse=False,
          raw=None, prompt_sha256=None):
    if raw is None:
        payload = {"schema": MODEL_SCHEMA, "source_sha256": raw_sha256(s.raw),
                   "claims": [BASE_CLAIM] if claims is None else claims}
        if reverse:
            payload = dict(reversed(list(payload.items())))
        raw = json.dumps(payload, indent=2 if reverse else None).encode("utf-8")
    return ModelObservation(run_id, model_id, version, prompt_sha256 or raw_sha256(PROMPT), raw)
