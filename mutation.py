#!/usr/bin/env python3
"""Prove that the check can fail: add one claim with no proof to a scratch copy and run check.py there.

    python3 mutation.py

Exit code 0 only if the check REFUSED the unproven claim. A check that can never fail proves nothing.
Standard library only. Your own claims.json is not touched.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLAIM = "I have 99 customers."


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="proof-profile-") as tmp:
        for name in ("check.py", "claims.json"):
            shutil.copy(HERE / name, tmp)
        path = Path(tmp) / "claims.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        first = next(k for k, v in data.items() if isinstance(v, list))
        data[first].append({"text": CLAIM})
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        res = subprocess.run([sys.executable, "check.py"], cwd=tmp, capture_output=True, text=True, timeout=60)
    print(f'added to a scratch copy: "{CLAIM}" (no proof)')
    print(res.stdout, end="")
    print("check.py exit code:", res.returncode)
    refused = res.returncode == 1 and "RESULT: FAIL" in res.stdout
    print("mutation:", "ok, the check refused it" if refused else "FAIL, the check accepted an unproven claim")
    return 0 if refused else 1


if __name__ == "__main__":
    sys.exit(main())
