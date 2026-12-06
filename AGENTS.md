# Notes for coding agents

A profile page that can be checked: every claim in one file, with its proof.

## Layout

- `claims.json`: the claims
- `check.py`: the check
- `mutation.py`: proves the check can fail
- `terminal.py`: draws the check's output
- `README.md`: every command block in it is the real output of a real run.
- `.github/workflows/ci.yml`: runs the lint and the tests below on every push.

## Check your work

Run these before you say a change is done. CI runs the same commands.

```
ruff check --select E9,F63,F7,F82 check.py mutation.py table.py terminal.py
python3 check.py
python3 mutation.py
```

## Rules

- Keep it small: no new dependencies, no new files unless the change needs them.
- A change in behaviour needs a test that fails without it.
- Never write an output into the README by hand. Run the command and paste what it printed. If a number in the
  README changes, run it again.
- Say what you did not test.
- Do not change `LICENSE`.
