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

## SalesMfast connector (3.3.0, run on the branch build before merging)
Install `dist/eo-pa.plugin` built from `feat/salesmfast-connector`. Use a copy of the practice folder.

| # | Do | Pass when |
|---|---|---|
| 1 | Open the plugin's Connectors tab | `salesmfast` is listed and says it runs in each session. Nothing leads to HighLevel |
| 2 | With `salesmfast.env` still empty, ask: run salesmfast_location | One line saying SalesMfast is not connected. This proves the tool runs in Cowork |
| 3 | Fill `salesmfast.env` with the demo token and Location ID, save, ask again | It returns `SMOrchestra Demo`. This proves the folder file and the network both work |
| 4 | Ask for open deals per stage in Medical Demo | 45 open, 1,542,750, unless someone changed the demo account |

Step 2 fails: the connector does not run in Cowork, so do not merge. Step 3 says it cannot reach SalesMfast: allow `services.leadconnectorhq.com` in the network settings and retry. If it still fails, do not merge; tell Claude what it said.
