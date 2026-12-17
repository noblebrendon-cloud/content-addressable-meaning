"""Reproduce the archived experiment from the release root with Python 3.10+."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys

BASE = Path(__file__).resolve().parent / "semantic_backlog_prototype"
MANIFEST = Path(__file__).resolve().parent / "PROTOTYPE_SHA256SUMS.txt"


def check(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("FAIL - " + message)


def check_files() -> None:
    rows = MANIFEST.read_text(encoding="ascii").splitlines()
    names = set()
    for row in rows:
        digest, name = row.split("  ", 1)
        check(name not in names and Path(name).name == name, "bad manifest entry")
        names.add(name)
        check(hashlib.sha256((BASE / name).read_bytes()).hexdigest() == digest,
              "digest mismatch for " + name)
    check(len(names) == 11 and "SHA256SUMS.txt" in names, "incomplete manifest")


def run(*args: str) -> bytes:
    return subprocess.check_output([sys.executable, "-B", *args], cwd=BASE)


def main() -> None:
    check_files()
    print("Verified all 11 original files.", flush=True)
    run("-m", "unittest", "-q")
    for name, flags in (("demo_summary.json", []), ("demo_receipts.json", ["--full"])):
        actual = run("demo.py", *flags).replace(b"\r\n", b"\n")
        check(actual == (BASE / name).read_bytes(), "demo differs from " + name)
    sys.path.insert(0, str(BASE))
    sys.dont_write_bytecode = True
    from semantic_backlog import verify_receipt
    archive = json.loads((BASE / "demo_receipts.json").read_bytes())
    check(len(archive["receipts"]) == 8, "receipt count")
    for name, receipt in archive["receipts"].items():
        replay = verify_receipt(receipt, archive["cases"][name]["receipt_sha256"])
        check(replay == receipt, "replay differs for " + name)
    check_files()
    print("PASS - both demos agree and all eight receipts replayed.")
    print("These checks establish consistency with the supplied files.")


if __name__ == "__main__":
    main()
