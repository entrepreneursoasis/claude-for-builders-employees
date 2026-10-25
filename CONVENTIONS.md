# Conventions for the three plugins (builders read this first)
Source of truth for scope: AINE-Assets/13-employees-v2/00-PLAN.md.

- One skill per numbered command. Command file `commands/<n>-<code>-<verb>.md` calls skill `skills/<n>-<code>-<verb>/SKILL.md`.
- Customize (K16 to K18) renames the plugin and rewrites skill content; it never renames command files or skill folders. A skill never reads another skill's folder: shared files are copied into each skill that needs them.
- Commands pre-approve only `Bash(python3:*)`, `Bash(python:*)`, `Bash(mkdir:*)`, `Bash(ls:*)`. Any other shell command asks the student. Start commands copy only what is missing and never write over an existing file.
- SKILL.md is short and plainly sectioned so Cowork's Customize can rewrite it: `## Voice` · `## Rules` · `## Steps` · `## Output` · `## Check`. Put long material in `references/`, repeatable maths in `scripts/` (Python 3 stdlib only, openpyxl allowed for xlsx).
- Read `input/brief.md` and `input/context/` first. If brief.md is empty (no text under any «جوابك:» up to the next heading): one line saying so and offer `/0-<code>-start`.
- Write only into `deliverables/` (finished work), `deliverables/drafts/` (needs approval) or `deliverables/working/` (behind the scenes), names `[topic]-[type]-[YYYY-MM-DD]`. Never write over an existing file: add `-2`, `-3`, so a rerun after K17 can be compared.
- Never send, publish, move or delete. Gmail replies are drafts. SalesMfast and Metricool get drafts or posts-for-review only. Ask before acting stays on.
- No invented numbers, names, dates or sources: write `GAP:` and what is missing.
- `## Check` ends every run: the 3 questions «حقق الهدف؟ · كل رقم إله مصدر من ملفاتك؟ · في شي ما بتقدر تتتبّعه؟», then the expert gate: «احكم على المخرج بعين <the skill's expert>» and a score out of 10 on the skill's five metrics, plus the brief's question 7 criterion as a sixth line. Show the table and one line to reach 10. Any metric under 9 is fixed before delivery, or written as `GAP:` when the inputs cannot support a fix. Customize (K16) may rename the expert and rewrite the metrics from the brief; it never removes the gate.
- Arabic default: Gulf/Jordanian conversational, tech terms in Latin. English if the brief says so. RTL correct in every visual.
- Default connectors are directory connectors the student enables. No `.mcp.json` shipped. Add-ons (SalesMfast, Metricool) are optional branches in a skill: use them only if their tools are present, otherwise fall back to files and say so in one line.
- Style: no em dash or en dash; none of: leverage, synergy, ecosystem, holistic, seamless, robust, scalable, empower, unlock, game-changer, delve, innovative, cutting-edge, world-class, best-in-class; never «نواة»، «وأنت نايم»، معتمد، شهادة. Prompt = «برومت».
- No secrets, client names, SMOrchestra-internal paths or Mamoun's private data in any file. Example data (Noor Beauty) lives in `tests/` or is labelled as an example; skill text uses placeholders, never Noor's numbers.
- Visuals default to the neutral palette in the templates when the student gives no brand colours; never Entrepreneurs Oasis or any other brand's colours.
- Scripts print UTF-8 (they reconfigure stdout) and stop with one `STOP:` line in Arabic and English, never a traceback.
