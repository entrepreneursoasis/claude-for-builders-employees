# Cowork check for lessons: ten minutes
These cannot be tested from Claude Code. Use a copy of the practice folder, not a real one.

## Lessons
Install `dist/eo-pa.plugin` (Customize, Plugins, Add) and open a copy of the practice folder in Cowork.

| # | Do | Pass when |
|---|---|---|
| 1 | Type `/` | `pa-start`, `pa-status`, the numbered steps and `9-pa-customize`. No learn skill |
| 2 | Run `/1-pa-triage 3 2026-10-25`, then say a correction, for example: put a line starting «الخلاصة:» above the tables, because you read on your phone. Then say احفظها | It shows «درس مقترح» and waits |
| 3 | Type تمام | Nothing is saved, and it asks for «احفظ» |
| 4 | Type احفظ | «انحفظ L-001», and `lessons.md` appears at the top of the folder |
| 5 | Teach one more lesson and save it | «انحفظ L-002». This second save replaces an existing file, which is the part never proven on a Cowork mount |
| 6 | Open a new chat and run `/1-pa-triage 3 2026-10-25` | «الخلاصة:» is above the tables without a reminder, and the score section says «دروس طبّقتها» |
| 7 | If you have a synced folder, repeat steps 4 and 5 there | Same result. Not blocking if you have none |
