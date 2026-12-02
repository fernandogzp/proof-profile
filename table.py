#!/usr/bin/env python3
"""Print every claim in claims.json as a Markdown table, to paste or pipe into a README.

    python3 table.py

Standard library only.
"""
import json
from pathlib import Path


def main() -> None:
    data = json.loads((Path(__file__).resolve().parent / "claims.json").read_text(encoding="utf-8"))
    print("| # | Claim | Proof |")
    print("|--:|---|---|")
    n = 0
    for items in data.values():
        if not isinstance(items, list):
            continue
        for item in items:
            n += 1
            proof = item["proof"]
            if proof["status"] == "public":
                cell = f"**public**: [{proof['url'].split('//')[1].split('/')[0]}]({proof['url']})"
            elif proof["status"] == "pending":
                cell = f"pending: {proof['note']}"
            else:
                cell = f"on request: {proof['show']}"
            print(f"| {n} | {item['text'].replace('|', '/')} | {cell} |")


if __name__ == "__main__":
    main()
