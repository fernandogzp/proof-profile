# proof-profile

A profile page that can be checked. Every claim on the page is a row in one file, with its proof. A script
checks the file. The page shows the script's real output.

## The idea

A profile is a list of claims: "I built X", "I found Y", "I run Z". Most profiles ask the reader to believe
them. This one sorts each claim into one of three kinds and says which is which:

- **public**: there is a URL anyone can open. The check opens it and requires an answer.
- **on request**: the claim is real but the proof is private. The file must say what you can show.
- **pending**: it cannot be public yet. The file must say why.

A claim with no proof at all fails the check. A number without the date it was measured fails the check.

## What is in the box

| File | What it does |
|---|---|
| `claims.json` | The claims. The ones here are examples; replace them with yours. |
| `check.py` | Checks the file. With `--online` it also opens every public URL. |
| `mutation.py` | Adds a claim with no proof to a scratch copy and confirms the check refuses it. |
| `table.py` | Prints the claims as a Markdown table for your README. |
| `terminal.py` | Runs the check and draws its output as `assets/terminal.svg`. |
| `.github/workflows/check.yml` | Runs `terminal.py` and commits the new picture. By hand, or every day if you turn the schedule on. |
| `.github/workflows/ci.yml` | Lints the scripts and runs `check.py` and `mutation.py` on every push. |

Everything is Python's standard library. There is nothing to install.

## Real output

Each block below is the command and what it printed in this repository. Nothing was edited.

```text
$ python3 check.py --online
checked 2026-12-02 16:20 UTC
ok   200 example[0] https://docs.python.org/3/library/json.html
ok   200 example[1] https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows
claims: 4  public=2  on_request=1  pending=1
RESULT: ok
```

```text
$ python3 mutation.py
added to a scratch copy: "I have 99 customers." (no proof)
checked 2026-12-02 16:20 UTC
claims: 4  public=2  on_request=1  pending=1
FAIL: example[4]: no proof (status is None)
RESULT: FAIL
check.py exit code: 1
mutation: ok, the check refused it
```

```text
$ python3 table.py
| # | Claim | Proof |
|--:|---|---|
| 1 | Python ships a JSON module in its standard library. | **public**: [docs.python.org](https://docs.python.org/3/library/json.html) |
| 2 | GitHub can run a workflow on a schedule. | **public**: [docs.github.com](https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows) |
| 3 | An example of a claim whose proof is private. | on request: say here what you can show, and how |
| 4 | An example of a claim that cannot be public yet. | pending: say here why, and what will make it public |
```

The picture that `terminal.py` drew from that run:

<img src="assets/terminal.svg" width="100%" alt="A terminal showing the command python3 check.py --online and its real output: two public URLs answered 200, four claims, result ok.">

## Use it

1. Copy these files into your profile repository (the one named like your user).
2. Replace the examples in `claims.json` with your claims. Keep the three kinds honest.
3. Run `python3 check.py --online` and `python3 mutation.py`.
4. Run `python3 terminal.py` and put `assets/terminal.svg` in your README. `python3 table.py` gives you the table.
5. To have the picture redrawn every day, uncomment the schedule in the workflow. It commits as the repository
   owner. Until then it runs only when you start it by hand.

To show more commands in the picture, add them to `COMMANDS` at the top of `terminal.py`. The last one is the
check.

## Limits

- **The check proves that a URL answers, not that it says what you claim.** A reader still has to open it.
- **"On request" is a promise, not a proof.** The check only requires that you say what you can show.
- **The number rule is crude.** It looks for two or more digits in a row, apart from years and ordinals, and
  asks for an `as_of` date. It can miss a number written in words and flag a number that is not a measurement.
- **Some sites refuse automated requests.** A page that answers 403 to a script fails the check even though
  a browser can open it.
- **The workflow has run once on GitHub, started by hand.** It redrew the picture and committed it as the
  repository owner. The daily schedule is commented out here and has not been exercised in this repository. If
  the check fails, the picture is redrawn with the failure and the job goes red; that path has not happened yet.

## Licence

MIT. See [LICENSE](LICENSE).

Fernando Gutiérrez Pardo
