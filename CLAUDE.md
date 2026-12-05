# claude-for-builders-employees
Three Cowork plugins for Entrepreneurs Oasis students. Builders read `CONVENTIONS.md` first; it is the rule set for every file here.
Claude acts as lead architect and repo admin: commit logical units, keep `claude plugin validate` and the golden tests green, push.
Lessons: every correction and every escaped bug lands in `.claude/lessons.md` (local, not committed) in the same turn. Re-read it before calling anything done.

## Checks before any commit
- `claude plugin validate .` and `claude plugin validate plugins/<name>`
- `python3 tests/golden/da/run_golden.py <itqan-projects-data.xlsx> [<compute_key.py>]` (needs Chrome for the 3 browser checks; pass the key when the xlsx is not in AINE-Assets/06-data), `tests/golden/da/test_failures.py`, `tests/golden/da/test_inputs.py`, `tests/golden/da/test_dashboard.py`, `tests/golden/pa/test_tracker.py`, `tests/golden/pa/test_meeting_prep.py`, `tests/golden/sms/test_renders.py` (re-render first), `tests/test_copies.py`, `tests/test_checks.py`, `tests/test_connectors.py`, `tests/test_customize.py`, `tests/test_stress_pack.py`, `tests/test_modes.py`, `tests/test_lessons.py`, `tests/test_output_pages.py`, `tests/test_runs.py`, `tests/test_extra_skills.py`
- No em or en dashes, no banned words (CONVENTIONS.md), no secrets, client names or internal paths
- `python3 tools/build_dist.py` for the fourteen files (per employee: `.plugin`, plugin zip, empty workspace, Itqan practice; plus the stress pack and the eo-pa extra skill zip)
