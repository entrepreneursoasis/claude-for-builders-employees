# Claude for Builders · Employees v2 · كلود Claude للبنّائين
Three simple Cowork plugins from Entrepreneurs Oasis (واحة روّاد الأعمال): `eo-pa` المساعد الشخصي التنفيذي, `eo-da` محلل البيانات, `eo-sms` أخصائي السوشيال ميديا.

## Install
Claude Desktop, Customize, Plugins, Add, Add marketplace, Add from a repository: `entrepreneursoasis/claude-for-builders-employees`. Install all three.

Or from a zip: download `eo-pa.zip`, `eo-da.zip` or `eo-sms.zip` from Skool, then Customize, Plugins, Add, upload the file.
Each plugin has a full Arabic guide: `plugins/<name>/README-AR.md`.

## Use
1. Make a folder for your employee and open it in Cowork.
2. Run `/0-pa-start`, `/0-da-start` or `/0-sms-start`: seven questions, folder and tools check.
3. Customize the plugin from your folder (prompt card K16), run the numbered commands, coach it (K17), lock in what it learned (K18).
Default tools: PA Gmail + Google Drive (+ Calendar) · DA Google Drive · SMs manual files. Add-ons: SalesMfast, Metricool, or any tool with a Connector.
Drafts only. Nothing is sent, published, moved or deleted on its own.

## For builders
Rules: `CONVENTIONS.md`. Tests: `tests/golden/da/run_golden.py`, `tests/golden/da/test_failures.py`, checklists in `tests/checklist-*.md`. Build: `python3 tools/build_dist.py` (per employee: `.plugin`, plugin zip, empty workspace, Itqan practice).

Entrepreneurs Oasis is an SMOrchestra company. Operated by SMOrchestra LLC.
