سجل تاريخي من التشغيل الأول على شركة التدريب السابقة (Noor Beauty). مش جزء من المنتج.

# Simulated Cowork runs · 2026-10-25
Record of runs made on 25 Oct with the earlier practice company (Noor Beauty). On 26 Oct the practice company became Itqan Engineering and Contracting; these results are kept as they ran, and the Itqan reruns are added here when done.

Each run: a fresh agent with no other context, the unzipped plugin (from `dist/eo-xx.zip`) and the unzipped Noor practice folder (`dist/eo-xx-noor-practice.zip`). It typed the commands in order and followed the command and SKILL.md files to the letter. Google tools were not connected, so the PA run used the offline fallbacks (inbox export, .ics, Drive files in `input/data/`). Findings were fixed the same day; the list below is what each run proved.

| Employee | Commands | Plan bar (00-PLAN section 3) | Result |
|---|---|---|---|
| DA | 0 to 4, about 4 min | 35 duplicates, 60 blank cities, 8 negatives, 6 zero prices, 45 spellings; net revenue 856,830 AED; TikTok 9.2% to 29.7%; ROAS under 1 everywhere (0.29 to 0.58); SK-001 0.5 months; dashboard total matches; brief with 3 findings, 1 decision, score | all PASS |
| PA | 0, triage (Sun 25), weekly (Sun 25), CEO brief (Thu 29), about 8.5 min | triage vs `golden/pa/expected-triage.md` on #1 to #19; weekly star rows and the «جاهزة ٩٠٪» contradiction; Thursday brief lines from the answer key | triage 19 of 19 in the expected or accepted bucket; contradiction caught (TikTok row «خطر», 90% not used); brief has E5, E6, serum 8 days, 4 of 5 influencers, invoice PG-2291, Mazen's final plan |
| SMs | 0 to 4, about 5.5 min | 3 posts with hook in line 1 and one CTA, numbers only from the facts file; infographic and 8-slide carousel at 1080x1350, RTL, brand colours; week plan on brief days; nothing published | all PASS; renders checked by eye |

## Second PA run (after the as-of date and practice START-HERE)
Ran exactly what the practice `START-HERE.md` lists, then one triage per morning (27, 28, 29 Oct) and a CEO brief rerun.
- Triage against `golden/pa/expected-triage.md`: 31 of 31 in the expected or accepted bucket, each judged on its own morning.
- Weekly: «جاهزة ٩٠٪» set against «٢ من ٥» in the meeting notes; row at risk, listed under تعارضات.
- CEO brief Thu 29: Lamsa 11:00 and the 1:1 at 15:00; urgent #25, #27, #28, #31; changes 85k→60k, 2/5→4/5, 12→8 days, new invoice; one decision. The rerun covered the same window.
- Fixed from it: reruns never overwrite (`-2`); whole-thread judgement; tag search also takes plan workstreams; stuck days from the date in the text; «بانتظار قرارك» status; decision priority order; the brief compares only with earlier CEO briefs.

## Fixed from these runs
- Dashboard counted 8 returns as orders (7,919, now 7,911 like the analysis); KPI cards now show change against the previous period.
- The shipped dashboard example carried Noor's answers: now placeholders.
- Add-ons were picked up by tool name; this Mac has live GoHighLevel social tools. Add-ons now need to be named in the brief or by the student, and the account is shown and confirmed first.
- Start commands: plugin template is the one read allowed outside the folder; employee name taken from the brief; K16 to K18 cards now in every START-HERE.md.
- Triage puts «أول شي تعمله الحين» on line 1 (Reem's Q7); drafts may ask for a date, never promise one.
- CEO brief: first run reads from the start of yesterday; local Drive files use their modified date.
- Light brand colours never carry text or numbers on a light background; source lines larger for phones; which post becomes the infographic is defined.
- Practice data: inbox export now dates every email and lists the newsletters; all four Drive seed folders included; offer.md filled from the seed only.

## Customize command runs (v2.1.0)
Fresh agents ran `/9-xx-customize` from the 2.1.0 zips on the practice folders, one per choice:
- SMs «خلّيه إلي من مجلدي»: table, «تمام», `deliverables/noor-SMs.plugin` 2.1.1; description starts with `noor-SMs`; every command and skill name kept.
- PA «ثبّت اللي علّمته» in a new chat: the 3 rules from `deliverables/working/noor-coaching-*.md`, each in the right skill and section; all 31 safety lines word for word.
- DA «بدّل أو زيد أداة» (HubSpot): address from the connector directory, added with `type` and `url` only; SalesMfast kept its two placeholders.
All three packages then installed in an isolated Claude profile at 2.1.1 and validate. Fixed from these runs: the company prefix applies to every choice, a section column in the table, the coaching source order, rules that override a references file, shared files edited everywhere, partner and team names allowed, brand colours in make-it-mine, the experts kept unless asked, and the build prints the description.

