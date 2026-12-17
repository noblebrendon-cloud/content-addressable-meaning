"""Offline, non-authoritative semantic backlog experiment. Python 3.10+; stdlib only.
No network, production imports, repository discovery, persistent writes or approval actions.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REFERENCE_COMMIT = "c58cfb16242ef9ea5ddfcd32f8b70bc189584548"
SCHEMA = "semantic-backlog-receipt.v1"
MEANING_SCHEMA = "semantic-backlog-meaning.v1"
MODEL_SCHEMA = "semantic-backlog-model-observation.v1"
POLICY_VERSION = "controlled-backlog-language.v1"
IMPLEMENTATION_VERSION = "0.1.0"
# Exact module-file identity, not an attestation of interpreter or loaded runtime integrity.
IMPLEMENTATION_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
MAX_BYTES = 65536
MAX_LINES = 128
MAX_INT = 2**53 - 1
AUTHORITY = "NONE: synthetic research evidence only; no approval, execution or canonical mutation."


class ValidationError(ValueError):
    pass


def _check_json(value: Any, depth: int = 0) -> None:
    """Restricted JSON profile; no floats, non-string keys, surrogates, or huge integers."""
    if depth > 32:
        raise ValidationError("JSON depth limit exceeded")
    t = type(value)
    if value is None or t is bool:
        return
    if t is int:
        if abs(value) > MAX_INT:
            raise ValidationError("integer outside supported range")
        return
    if t is str:
        try:
            value.encode("utf-8", "strict")
        except UnicodeError as exc:
            raise ValidationError("invalid Unicode string") from exc
        return
    if t is list:
        for x in value:
            _check_json(x, depth + 1)
        return
    if t is dict:
        for k, v in value.items():
            if type(k) is not str:
                raise ValidationError("JSON object keys must be strings")
            _check_json(k, depth + 1)
            _check_json(v, depth + 1)
        return
    raise ValidationError("unsupported JSON type: " + t.__name__)


def canonical_bytes(value: Any) -> bytes:
    _check_json(value)
    # Deliberately a restricted Python JSON profile, NOT a claim of RFC 8785 compliance.
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii")


def raw_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def stable_hash(value: Any) -> str:
    """Baseline: same serialization pattern as the reference commit (within this profile)."""
    return raw_sha256(canonical_bytes(value))


def domain_hash(domain: str, value: Any) -> str:
    return raw_sha256(("semantic-backlog/" + domain + "\0").encode("ascii") + canonical_bytes(value))


def _unique_pairs(pairs: list) -> dict:
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValidationError("duplicate JSON key: " + k)
        obj[k] = v
    return obj


def _reject_number(_: str) -> None:
    raise ValidationError("floating-point and non-finite JSON numbers are unsupported")


def strict_json(data: bytes) -> Any:
    _raw(data, "JSON")
    try:
        obj = json.loads(data.decode("utf-8", "strict"), object_pairs_hook=_unique_pairs,
                         parse_float=_reject_number, parse_constant=_reject_number)
        _check_json(obj)
        return obj
    except (UnicodeError, json.JSONDecodeError, RecursionError, ValueError) as exc:
        if isinstance(exc, ValidationError):
            raise
        raise ValidationError("invalid JSON") from exc


# The aliases are stipulated equivalences in this controlled language, NOT universal synonyms.
ALIASES = {
    "actor": {"operator": ["the operator", "the human operator"],
              "reviewer": ["the reviewer"], "system": ["the review system"]},
    "modality": {"required": ["must", "is required to"],
                 "prohibited": ["must not", "is forbidden to", "is not permitted to"],
                 "permitted": ["may", "is permitted to"]},
    "action": {"preserve": ["preserve", "retain", "keep"],
               "verify": ["verify", "check"], "publish": ["publish", "release"],
               "modify": ["modify", "change"]},
    "target": {"source_report": ["the source report", "the original report"],
               "backlog_record": ["the backlog record", "the backlog entry"],
               "review_evidence": ["the review evidence", "the review evidence bundle"]},
    "phase": {"before_review": ["before review", "prior to review"],
              "after_review": ["after review", "following review"],
              "before_export": ["before export", "prior to export"],
              "after_export": ["after export", "following export"]},
}
# Explicit complete-sentence grammar, one claim per nonblank line.
TEMPLATES = [
    "for {item}, {actor} {modality} {action} {target} {phase}.",
    "{phase}, for {item}, {actor} {modality} {action} {target}.",
    "{actor} {modality} {action} {target} {phase} for {item}.",
]
FIELDS = frozenset({"item", *ALIASES})
ITEM_PATTERN = r"bl-[0-9]{3,8}"
POLICY = {
    "version": POLICY_VERSION, "aliases": ALIASES, "templates": TEMPLATES,
    "item_pattern": ITEM_PATTERN, "one_item_per_source": True,
    "source_profile": "ASCII printable plus tabs and LF/CRLF; one sentence per nonblank line; ASCII case and horizontal spacing ignored",
    "claim_collection": "set; duplicate occurrences remain in evidence; sorted by canonical bytes",
    "contradiction": "same item, actor, action, target, phase; prohibited versus required or permitted",
    "json_profile": "sorted keys, compact separators, ensure_ascii, no floats, safe integers, UTF-8 input",
    "model_policy": "exact coverage by independent grammar; model observations never confer authority",
}
POLICY_SHA256 = domain_hash("policy/v1", POLICY)


def _lookup(field: str, value: str) -> str:
    if type(value) is not str:
        raise ValidationError("claim field is not a string: " + field)
    if not re.fullmatch(r"[\x20-\x7e\t]+", value):
        raise ValidationError("unsupported characters in claim: " + field)
    v = " ".join(value.lower().split())
    if field == "item":
        if not re.fullmatch(ITEM_PATTERN, v):
            raise ValidationError("invalid backlog item")
        return v.upper()
    for canonical, aliases in ALIASES[field].items():
        if v == canonical or v in aliases:
            return canonical
    raise ValidationError("unknown claim value: " + field)


def normalize_claim(value: Any) -> dict:
    if type(value) is not dict or set(value) != FIELDS:
        raise ValidationError("claim fields must exactly match schema")
    return {field: _lookup(field, value[field]) for field in sorted(FIELDS)}


def _pattern(template: str) -> re.Pattern:
    fragments = {"item": "(?P<item>" + ITEM_PATTERN + ")"}
    for field, aliases in ALIASES.items():
        terms = sorted({x for values in aliases.values() for x in values}, key=lambda s: (-len(s), s))
        fragments[field] = "(?P<" + field + ">" + "|".join(re.escape(x) for x in terms) + ")"
    return re.compile(re.escape(template).replace(r"\{", "{").replace(r"\}", "}").format(**fragments), re.ASCII)


PATTERNS = tuple(_pattern(t) for t in TEMPLATES)


def claim_set(claims: list[dict]) -> list[dict]:
    unique = {canonical_bytes(c): c for c in claims}
    return [unique[key] for key in sorted(unique)]


def _scope(claim: dict) -> tuple:
    return tuple(claim[k] for k in ("item", "actor", "action", "target", "phase"))


def contradictions(left: list[dict], right: list[dict] | None = None) -> list[dict]:
    if right is None:
        right = left
    conflicts = []
    for a in left:
        for b in right:
            modes = {a["modality"], b["modality"]}
            if _scope(a) == _scope(b) and "prohibited" in modes and len(modes) > 1:
                pair = sorted([a, b], key=canonical_bytes)
                conflicts.append({"first": pair[0], "second": pair[1]})
    unique = {canonical_bytes(c): c for c in conflicts}
    return [unique[k] for k in sorted(unique)]


def _raw(value: bytes, label: str) -> None:
    if type(value) is not bytes or len(value) > MAX_BYTES:
        raise ValidationError(label + " must be bytes of at most 65536 bytes")


def _id(value: str, label: str) -> None:
    if type(value) is not str or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", value):
        raise ValidationError("invalid " + label)


def _digest(value: str, label: str) -> None:
    if type(value) is not str or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValidationError("invalid " + label)


@dataclass(frozen=True)
class Source:
    source_id: str
    revision: str
    backlog_id: str
    raw: bytes

    def __post_init__(self):
        _id(self.source_id, "source_id")
        _id(self.revision, "revision")
        if _lookup("item", self.backlog_id) != self.backlog_id:
            raise ValidationError("backlog_id must be canonical")
        _raw(self.raw, "source")


@dataclass(frozen=True)
class ModelObservation:
    run_id: str
    model_id: str
    model_version: str
    prompt_sha256: str
    raw: bytes
    # This experiment accepts only simulated observations; not a real model adapter.
    kind: str = "synthetic"

    def __post_init__(self):
        for name in ("run_id", "model_id", "model_version"):
            _id(getattr(self, name), name)
        _digest(self.prompt_sha256, "prompt_sha256")
        _raw(self.raw, "model output")
        if self.kind != "synthetic":
            raise ValidationError("only synthetic model observations are supported")


def extract(source: Source) -> tuple[list[dict], list[dict]]:
    """Independent, complete-coverage parser. No inference beyond the pinned grammar."""
    if not re.fullmatch(rb"(?:[\x20-\x7e\t]|\r?\n)*", source.raw):
        raise ValidationError("unsupported source characters or line endings")
    raw_lines = source.raw.splitlines(keepends=True)
    if len(raw_lines) > MAX_LINES:
        raise ValidationError("too many source lines")
    evidence = []
    offset = 0
    for number, raw_line in enumerate(raw_lines, 1):
        # The exact full line (including original CRLF/LF) is preserved via byte offsets.
        text = raw_line.decode("ascii").rstrip("\r\n")
        normalized = " ".join(text.lower().split())
        if normalized:
            matches = [p.fullmatch(normalized) for p in PATTERNS]
            matches = [m for m in matches if m is not None]
            if len(matches) != 1:
                raise ValidationError(f"unrecognized or ambiguous source sentence at line {number}")
            claim = normalize_claim(matches[0].groupdict())
            if claim["item"] != source.backlog_id:
                raise ValidationError(f"source backlog binding mismatch at line {number}")
            evidence.append({"line": number, "byte_start": offset, "byte_end": offset + len(raw_line),
                             "line_sha256": raw_sha256(raw_line), "claim": claim})
        offset += len(raw_line)
    if not evidence:
        raise ValidationError("no recognized source claims")
    return claim_set([e["claim"] for e in evidence]), evidence


def _keys(obj: Any, keys: set[str], label: str) -> None:
    if type(obj) is not dict or set(obj) != keys:
        raise ValidationError("unexpected or missing fields in " + label)


def _model_claims(source: Source, observation: ModelObservation) -> list[dict]:
    doc = strict_json(observation.raw)
    _keys(doc, {"schema", "source_sha256", "claims"}, "model output")
    if doc["schema"] != MODEL_SCHEMA or doc["source_sha256"] != raw_sha256(source.raw):
        raise ValidationError("model schema or source digest mismatch")
    if type(doc["claims"]) is not list or not 1 <= len(doc["claims"]) <= MAX_LINES:
        raise ValidationError("model claims must be a nonempty bounded list")
    return claim_set([normalize_claim(c) for c in doc["claims"]])


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _unb64(text: str) -> bytes:
    try:
        data = base64.b64decode(text, validate=True)
        if _b64(data) != text:
            raise ValidationError("noncanonical base64")
        return data
    except (ValueError, TypeError, binascii.Error) as exc:
        raise ValidationError("invalid base64") from exc


def evaluate(source: Source, model: ModelObservation) -> dict:
    """Always emit provenance for bounded inputs, including HOLD results. No side effects."""
    if type(source) is not Source or type(model) is not ModelObservation:
        raise ValidationError("invalid evaluation input types")
    body = {
        "schema": SCHEMA, "reference_commit": REFERENCE_COMMIT,
        "policy_version": POLICY_VERSION, "policy_sha256": POLICY_SHA256,
        "implementation_version": IMPLEMENTATION_VERSION, "implementation_sha256": IMPLEMENTATION_SHA256,
        "authority": AUTHORITY,
        "source": {"source_id": source.source_id, "revision": source.revision,
                   "backlog_id": source.backlog_id, "raw_b64": _b64(source.raw),
                   "raw_sha256": raw_sha256(source.raw)},
        "model": {"run_id": model.run_id, "model_id": model.model_id,
                  "model_version": model.model_version, "prompt_sha256": model.prompt_sha256,
                  "kind": model.kind, "raw_b64": _b64(model.raw), "raw_sha256": raw_sha256(model.raw)},
        "status": "HOLD", "reason": None, "meaning": None, "semantic_sha256": None,
        "source_evidence": [], "conflicts": [], "candidate_claims": None,
    }
    try:
        claims, evidence = extract(source)
        body["source_evidence"] = evidence
        body["conflicts"] = contradictions(claims)
        if body["conflicts"]:
            raise ValidationError("source contains contradictory claims")
        proposed = _model_claims(source, model)
        body["candidate_claims"] = proposed
        if proposed != claims:
            raise ValidationError("model claims do not exactly cover independently validated source")
        meaning = {"schema": MEANING_SCHEMA, "policy_sha256": POLICY_SHA256, "claims": claims}
        body.update(status="VALIDATED_EVIDENCE", meaning=meaning,
                    semantic_sha256=domain_hash("meaning/v1", meaning))
    except ValidationError as exc:
        body["reason"] = str(exc)
    return {"body": body, "receipt_sha256": domain_hash("receipt/v1", body)}


def verify_receipt(receipt: dict, expected_receipt_sha256: str) -> dict:
    """Check an externally pinned digest AND replay from embedded original evidence.
    The caller must obtain the expected pin independently; a self-reported pin is not authentication.
    """
    _digest(expected_receipt_sha256, "expected receipt digest")
    _keys(receipt, {"body", "receipt_sha256"}, "receipt")
    body = receipt["body"]
    if receipt["receipt_sha256"] != expected_receipt_sha256 or domain_hash("receipt/v1", body) != expected_receipt_sha256:
        raise ValidationError("receipt digest does not match pinned digest")
    try:
        s, m = body["source"], body["model"]
        source = Source(s["source_id"], s["revision"], s["backlog_id"], _unb64(s["raw_b64"]))
        model = ModelObservation(m["run_id"], m["model_id"], m["model_version"],
                                 m["prompt_sha256"], _unb64(m["raw_b64"]), m["kind"])
        replay = evaluate(source, model)
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValidationError("malformed receipt evidence") from exc
    if canonical_bytes(replay) != canonical_bytes(receipt):
        raise ValidationError("receipt replay mismatch")
    return replay


def compare_backlog(baseline: dict, baseline_pin: str, candidate: dict, candidate_pin: str) -> dict:
    """Read-only comparison against a caller-selected, independently pinned baseline."""
    b = verify_receipt(baseline, baseline_pin)["body"]
    c = verify_receipt(candidate, candidate_pin)["body"]
    result = {"authority": AUTHORITY, "baseline_receipt_sha256": baseline_pin,
              "candidate_receipt_sha256": candidate_pin, "status": "HOLD", "reason": None,
              "added": [], "removed": [], "conflicts": []}
    if b["source"]["backlog_id"] != c["source"]["backlog_id"]:
        result["reason"] = "backlog item mismatch"
    elif b["status"] != "VALIDATED_EVIDENCE" or c["status"] != "VALIDATED_EVIDENCE":
        result["reason"] = "baseline or candidate held"
    else:
        old, new = b["meaning"]["claims"], c["meaning"]["claims"]
        result["added"] = [x for x in new if x not in old]
        result["removed"] = [x for x in old if x not in new]
        result["conflicts"] = contradictions(old, new)
        if b["semantic_sha256"] == c["semantic_sha256"]:
            result["status"] = "MATCH"
        elif result["conflicts"]:
            result["status"] = "CONTRADICTION"
        else:
            result["status"] = "CHANGED_MEANING"
    return result


class ReplayIndex:
    """Process-local experiment only. No persistent ledger, freshness or authorization claim."""
    def __init__(self):
        self._sources: dict = {}
        self._runs: dict = {}

    def observe(self, receipt: dict, expected_pin: str) -> str:
        body = verify_receipt(receipt, expected_pin)["body"]
        source, model = body["source"], body["model"]
        key = (source["source_id"], source["revision"])
        binding = (source["backlog_id"], source["raw_sha256"])
        run = model["run_id"]
        if key in self._sources and self._sources[key] != binding:
            raise ValidationError("source revision reused with different binding")
        if run in self._runs:
            if self._runs[run] != expected_pin:
                raise ValidationError("model run ID reused with different receipt")
            return "REPLAY_NOOP"
        self._sources[key] = binding
        self._runs[run] = expected_pin
        return "OBSERVED_EVIDENCE" if body["status"] == "VALIDATED_EVIDENCE" else "OBSERVED_HOLD"
