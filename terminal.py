#!/usr/bin/env python3
"""Run the commands in COMMANDS and draw their output, exactly as it came out, as assets/terminal.svg.

    python3 terminal.py

Nothing in the picture is typed by hand. Standard library only. If the check fails, the picture is redrawn WITH
the failure, and the failure is reported to the workflow.
"""
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
OUT = REPO / "assets" / "terminal.svg"

# The commands to run and show, in order. The LAST one is the check: its exit code decides pass or fail.
COMMANDS = ["python3 check.py --online"]

AMBER = "#ffb454"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


def run(cmd: str) -> tuple[list[str], int]:
    """Run one command in this repository and return (its output lines, its exit code)."""
    res = subprocess.run(["bash", "-c", "set -o pipefail; " + cmd], cwd=REPO, capture_output=True, text=True, timeout=180)
    return (res.stdout + res.stderr).rstrip("\n").split("\n"), res.returncode


def lines() -> tuple[list[str], int]:
    """Every command with its output, and the exit code of the last one."""
    rows, rc = [], 0
    for cmd in COMMANDS:
        out, rc = run(cmd)
        first, *rest = cmd.split("\n")
        rows += ([""] if rows else []) + ["$ " + first, *rest, *out]
    return rows, rc


def svg(rows: list[str], static: bool = False) -> str:
    total, first, step = 30.0, 0.3, 0.13
    size = min(14.0, 818 / (max(len(x) for x in rows) * 0.602))
    pitch = round(size * 1.6, 1)
    height = int(44 + len(rows) * pitch + 22)
    css, out = [], []
    for i, line in enumerate(rows):
        if not line:
            continue
        a = (first + i * step) / total * 100
        if not static:
            css.append(f"@keyframes l{i}{{0%,{a:.2f}%{{opacity:0}}{a + 0.3:.2f}%,98%{{opacity:1}}100%{{opacity:0}}}}"
                       f".l{i}{{animation:l{i} {total}s linear infinite}}")
        safe = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        out.append(f'<text class="l{i}" x="30" y="{44 + i * pitch:.1f}" xml:space="preserve">{safe}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {height}" role="img" aria-labelledby="t d">
<title id="t">Commands and their real output</title>
<desc id="d">The check of every claim in claims.json, with the output it printed.</desc>
<defs>
  <filter id="glow" x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation="1.7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".28"/></pattern>
  <radialGradient id="tube" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient>
  <style>{''.join(css)}@media (prefers-reduced-motion: reduce){{text{{animation:none!important;opacity:1}}}}</style>
</defs>
<rect x="1" y="1" width="878" height="{height - 2}" rx="14" fill="#120b02" stroke="#3a2608"/>
<g font-family="{MONO}" font-size="{size:.2f}" fill="{AMBER}" filter="url(#glow)">{''.join(out)}</g>
<rect x="1" y="1" width="878" height="{height - 2}" rx="14" fill="url(#scan)"/><rect x="1" y="1" width="878" height="{height - 2}" rx="14" fill="url(#tube)"/>
</svg>
"""


def main() -> int:
    rows, check_rc = lines()
    OUT.write_text(svg(rows), encoding="utf-8")
    print("\n".join(rows))
    print(f"-- drew {OUT.relative_to(REPO)}; the check exited {check_rc}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.write(f"check_rc={check_rc}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
