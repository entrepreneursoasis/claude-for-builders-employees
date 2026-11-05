# Cowork check for 3.0.0: five minutes, run before merging
These three cannot be tested from Claude Code. Install `dist/eo-da.plugin` and `dist/eo-pa.plugin` (Customize, Plugins, Add), then open `eo-da-itqan-practice` in Cowork.

| # | Do | Pass when |
|---|---|---|
| 1 | Type `/` in Cowork | `0-da-start`, `8-da-status` and the numbered steps such as `1-da-check` all appear, each once |
| 2 | Run `/0-da-start auto`, answer «على جهازك», say «تمام» at the cleaning rules | The next steps start by themselves, and each ends with one line of score and file |
| 3 | In a PA folder, schedule `/2-pa-ceo-brief` as the student guide `n3-3-schedule-tasks-ar.html` teaches | The scheduled run fires and writes the brief |

If step 2 stops after one step, the `Skill` tool did not chain in Cowork: report it before merging.

Also open, not blocking the merge:
- Synced folder: someone with Google Drive for desktop or OneDrive opens a synced copy of a working folder and runs `/0-da-start auto`. If the scripts cannot read it, setup should recommend local plus connectors.
- Live Supermetrics data needs a plan that includes AI Chats. The team has no licence today (`LICENSE_NOT_FOUND`).
