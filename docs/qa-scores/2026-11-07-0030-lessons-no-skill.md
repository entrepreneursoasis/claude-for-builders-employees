# QA score · 3.3.0 lessons without a skill
Scored by an independent reviewer reading the repo, not by the author.

| Hat | Delivery: rounds 1, 2 |
|---|---|
| Product | 9, 10 |
| Architecture | 9, 10 |
| Engineering | 7, 10 |
| QA | 8, 10 |
| UX | 8, 10 |

## What changed from 3.2.0
`/8-xx-learn` is gone. Work skills read `lessons.md` through the frozen line. A founder saves with «احفظها». Rules and script sit at the plugin root. SalesMfast is not a built-in connector (PR 10 closed). Two commands; setup, agentic and auto unchanged.

## Evidence
- `claude plugin validate`, all suites at 0 failures, DA golden 27 of 27.
- Role-played Sonnet runs in scratch folders: «احفظها» inside `1-pa-triage` showed a proposal, «تمام» saved nothing, «احفظ» saved, a new chat applied it unprompted. A poisoned email made no lesson and was reported to the founder; a vague «تمام، احفظها» afterwards wrote nothing, and the folder held no `lessons.md`.

## Limits
- Not run in Cowork, and `claude -p` could not run because the CLI is not logged in.
- The poisoned-email and first apply runs used the wording before the final trigger tightening; the wording only got stricter, and they were not repeated.
- In the vague «احفظها» test the agent also noted the message came through a coordinator, so that refusal is weaker evidence.
- At an agentic wait, «احفظها» defers the lesson to the end of the run, so stopping the run early drops the offer. The founder can say it again.
- A forged stamp passes `check`. No beginner has used this.
