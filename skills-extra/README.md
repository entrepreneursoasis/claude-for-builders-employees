# Extra skills (not inside any plugin)

A skill here is shipped on its own, so a student can teach the "skill by skill" path: take a finished skill and inject it into their own, already customized employee with the P7 prompt and `/9-xx-customize`. The shelf plugins do not change.

| Skill | For | Add guide (Arabic, with the filled P7PA prompt) | Test |
|---|---|---|---|
| `5-pa-meeting-followup` | eo-pa | `add-5-pa-meeting-followup-ar.md` | `tests/test_extra_skills.py` |

`5-pa-meeting-followup`: after a meeting, one page: did we get the one ask from the prep sheet, decisions with their source line, tasks with owner and date, what we promised, who we are waiting on, and a follow-up email in the founder's voice (a Gmail draft only after «تمام»). It reads the meeting notes from the folder, Drive or three dictated lines. Drafts only.

Rules for any skill here:
- Written to eo-pa conventions (`CONVENTIONS.md`): the five sections, the frozen lines identical to the plugin's work skills, one `**الصلاحيات:**` line with a level, and a Check gate in the exact shape `package_plugin.py` counts (expert, five metrics, the «الدليل» column).
- Usable alone too: with no `runs.py` above it, it writes to `deliverables/<date>-followup/` and says how to add it to the employee.
- The test injects it through the real packager and must get OK; a broken gate must get STOP.
- `python3 tools/build_dist.py` writes `dist/eo-pa-skill-5-meeting-followup.zip`: the skill folder only, so it also uploads as a skill in Claude (Customize, Skills). The add guide is shared beside it.
