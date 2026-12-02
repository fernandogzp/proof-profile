#!/usr/bin/env python3
"""Check claims.json: every claim on this profile has a proof, and every public proof answers.

    python3 check.py            rules only
    python3 check.py --online   also open each public URL and require a 200

Standard library only. Exit code 0 only if nothing fails. The profile page is built only when this passes.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ALLOWED = {"public", "on_request", "pending"}


def main() -> int:
    data = json.loads((Path(__file__).parent / "claims.json").read_text(encoding="utf-8"))
    sections = [k for k, v in data.items() if isinstance(v, list)]
    counts = dict.fromkeys(sorted(ALLOWED), 0)
    fails, urls = [], []

    for section in sections:
        for i, item in enumerate(data[section]):
            where = f"{section}[{i}]"
            proof = item.get("proof") or {}
            status = proof.get("status")
            if not item.get("text"):
                fails.append(f"{where}: empty claim")
            if status not in ALLOWED:
                fails.append(f"{where}: no proof (status is {status!r})")
                continue
            counts[status] += 1
            if status == "public":
                if str(proof.get("url", "")).startswith("https://"):
                    urls.append((where, proof["url"]))
                else:
                    fails.append(f"{where}: public proof needs an https URL")
            if status == "on_request" and not proof.get("show"):
                fails.append(f"{where}: on_request must say what can be shown")
            if status == "pending" and not proof.get("note"):
                fails.append(f"{where}: pending must say why")
            # a measured number needs the date it was measured (years and ordinals are not measurements)
            bare = re.sub(r"\b(19|20)\d{2}\b|\b\d+(st|nd|rd|th)\b", "", item.get("text", ""))
            if re.search(r"\d{2,}", bare) and not item.get("as_of"):
                fails.append(f"{where}: a number without as_of")

    print("checked", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    if "--online" in sys.argv:
        for where, url in urls:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (profile-check)"})
            try:
                code = urllib.request.urlopen(req, timeout=20).status
            except urllib.error.HTTPError as exc:
                code = exc.code
            except OSError as exc:
                code = f"error: {exc}"
            print(f"{'ok  ' if code == 200 else 'FAIL'} {code} {where} {url}")
            if code != 200:
                fails.append(f"{where}: {url} answered {code}")

    total = sum(counts.values())
    print(f"claims: {total}  public={counts['public']}  on_request={counts['on_request']}  pending={counts['pending']}")
    for f in fails:
        print("FAIL:", f)
    print("RESULT:", "FAIL" if fails else "ok")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
