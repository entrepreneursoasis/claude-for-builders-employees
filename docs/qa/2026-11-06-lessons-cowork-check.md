# Cowork check for 3.2.0 lessons and the bridge spike: ten minutes, run before merging
These cannot be tested from Claude Code. Use a copy of the practice folder, not a real one.

## Lessons
Install `dist/eo-pa.plugin` (Customize, Plugins, Add) and open a copy of the practice folder in Cowork.

| # | Do | Pass when |
|---|---|---|
| 1 | Type `/` | `8-pa-learn` appears, once |
| 2 | Run `/1-pa-triage 3 2026-10-25`, then say a correction, for example: put a line starting «الخلاصة:» above the tables, because you read on your phone. Then run `/8-pa-learn` | It shows «درس مقترح» and waits |
| 3 | Type تمام | Nothing is saved, and it asks for «احفظ» |
| 4 | Type احفظ | «انحفظ L-001», and `lessons.md` appears at the top of the folder |
| 5 | Teach one more lesson and save it | «انحفظ L-002». This second save replaces an existing file, which is the part never proven on a Cowork mount |
| 6 | Open a new chat and run `/1-pa-triage 3 2026-10-25` | «الخلاصة:» is above the tables without a reminder, and the score section says «دروس طبّقتها» |
| 7 | If you have a synced folder, repeat steps 4 and 5 there | Same result. Not blocking if you have none |

## Bridge spike (Step B of the SalesMfast connector)
Install `salesmfast-bridge-spike.plugin`, open any folder in Cowork, and say: run the spike_info tool.

Pass when it prints python, home resolved True, home writable True, and can open a local page yes. Paste the output to Claude, then remove the spike plugin. It reads no account and writes nothing.

If the tool does not exist, the bridge did not carry the plugin server, and the Customize connector stops there.
