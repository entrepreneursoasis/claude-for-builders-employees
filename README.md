# Claude for Builders · Employees v2 · كلود Claude للبنّائين
Three simple Cowork plugins from Entrepreneurs Oasis (واحة روّاد الأعمال): `eo-pa` المساعد الشخصي التنفيذي, `eo-da` محلل البيانات, `eo-sms` أخصائي السوشيال ميديا.

## Install
Claude Desktop, Customize, Plugins, Add, Add marketplace, Add from a repository: `entrepreneursoasis/claude-for-builders-employees`. Install all three.

Or from a zip: download `eo-pa.zip`, `eo-da.zip` or `eo-sms.zip` from Skool, then Customize, Plugins, Add, upload the file.
Each plugin has a full Arabic guide: `plugins/<name>/README-AR.md`.

## Use
1. Make a folder for your employee and open it in Cowork.
2. Run `/pa-start setup` (or `/da-start`, `/sms-start`): where your work lives, seven questions, a readiness table.
3. First run: `/pa-start agentic`, step by step with your approval. Once you trust it: `/pa-start auto`. Each step must reach 9 on every line, or it asks you for the missing data.
4. Any time: `/pa-status` shows what is done and the next step.
5. Corrected it? `/8-pa-learn` saves that as a lesson in `lessons.md`, so it applies from the next run. Permanent habits go through `/9-pa-customize`.
5. Customize the plugin from your folder (prompt card K16), coach it (K17), lock in what it learned (K18).
Default tools: PA Gmail + Google Drive (+ Calendar) · DA Google Drive · SMs manual files. Add-ons: SalesMfast, Metricool, Supermetrics (paid, read only), or any tool with a Connector.
Drafts only. Nothing is sent, published, moved or deleted on its own.

## Upgrading to 3.1
The two commands lost their numbers: `/pa-start` and `/pa-status` (same for `da` and `sms`). The numbered steps keep theirs.

3.1.1 corrects K16 in `START-HERE.md`: the plugin keeps its name, your company name goes first in the description.

## Upgrading to 3.0
Your working folder carries over: `INDEX.md` is added on the next start. The numbered steps keep their names, now as skills. A customized plugin built on 2.x stays on the old version until you rebuild it with `/9-xx-customize`.

## For builders
Rules: `CONVENTIONS.md`. Tests: `tests/golden/da/run_golden.py`, `tests/golden/da/test_failures.py`, checklists in `tests/checklist-*.md`. Build: `python3 tools/build_dist.py` (per employee: `.plugin`, plugin zip, empty workspace, Itqan practice).

Entrepreneurs Oasis is an SMOrchestra company. Operated by SMOrchestra LLC.
