# eo-sms golden test · Reem / Noor Beauty
Inputs: `workspace/` (brief in Gulf Arabic, LinkedIn, 3 pillars; voice; 3 practice example posts; `input/data/noor-facts.md` with every number taken from the eo-da golden answers on `noor-beauty-data.xlsx`).
Outputs: `out/`, produced by following each skill's Steps on that workspace, rendered with Chrome headless through `plugins/eo-sms/skills/2-sms-infographic/scripts/render.py`, and inspected by eye.
Bar: `13-employees-v2/00-PLAN.md` section 3, SMs rows.

| Plan bar | Expected | Actual | File | Result |
|---|---|---|---|---|
| 3 posts | 3 posts, one per pillar | 3 posts: أرقامي الحقيقية · قنوات البيع · خلف الكواليس | `out/noor-posts-2026-10-25.md` | PASS |
| Hook in line 1 | first line ≤ 12 words, number or confession | 10, 9, 8 words; two open on a number, one on a confession | same | PASS |
| One CTA | one question, last line | one closing question per post (post 3 had a second question; rewritten) | same | PASS |
| Voice matches the 3 examples | opens on a number or confession, short lines, closes with a question, «صراحة / الحين / وايد» register | matches; checked by eye against `workspace/input/references/` | same | PASS (human re-check in checklist) |
| Arabic dialect as briefed | Gulf conversational, tech terms in Latin | Gulf («وش»، «الحين»، «مو»، «يجيني»), ROAS / TikTok Shop / SKU in Latin | same | PASS |
| No banned words, no dashes | none | none | `python3 tests/golden/sms/check_posts.py out/noor-posts-2026-10-25.md workspace/input/brief.md workspace/input/data/noor-facts.md`: 19 of 19 PASS | PASS |
| Every number has a source | every number in the facts file | all numbers found in `noor-facts.md`; each post lists its source | same | PASS |
| Infographic RTL, Arabic shaping | right to left, joined letters, Latin tokens not flipped | correct; source line order fixed with `<span class="ltr">` after the first render showed it reversed | `out/noor-infographic-2026-10-25.png` | PASS |
| Infographic 1080x1350 | exact | 1080x1350 (PNG header) | same | PASS |
| Infographic brand colours | plum #4A1E3F, rose gold #C9A27E, cream #F7F1EA | all three; hero number in plum for contrast, rose gold as the accent bar | same | PASS |
| Carousel 7 to 9 slides, cover hook, CTA last | 7 to 9 | 8 slides: cover, 5 numbers, summary, CTA | `out/noor-carousel-2026-10-25-01.png` to `-08.png` | PASS |
| Carousel RTL, shaping, 1080x1350 | exact, correct | every slide 1080x1350; big numbers right-aligned after a fix (first render left-aligned them) | same | PASS |
| Carousel PDF for LinkedIn | one PDF, one page per slide | 8 pages, 810x1013 pt (1080x1350 px) | `out/noor-carousel-2026-10-25.pdf` | PASS |
| Week plan | 3 posts + 2 assets on brief days and times, as a file | Sun 20:00 post 1 + infographic, Tue 12:00 post 2 + carousel, Thu 20:00 post 3; `.md` and `.csv` (UTF-8 with BOM) | `out/noor-week-plan-2026-10-25.md`, `.csv` | PASS |
| With the add-on, drafts only | never publish | no add-on in this run; skill creates drafts only and waits for «تمام» | `plugins/eo-sms/skills/4-sms-plan/SKILL.md` | NOT RUN (Ruba, checklist) |
| No browser | one line, exit 0 | `RENDER_NO_BROWSER=1 render.py ...` prints the manual export line, exit 0 | render.py | PASS |

**15 of 15 runnable rows pass.** The add-on row runs in Cowork with SalesMfast or Metricool connected (`tests/checklist-sms.md`).
Renders re-checked with `tests/golden/sms/test_renders.py` (27 of 27 pass): the first PNG set was older than its HTML, so slide 8 still showed a dark CTA while the HTML had the brand rose gold. Re-rendered; the test now fails any PNG older than its HTML.
Fixes the test forced: posts were 71 to 79 words (floor 80) and post 3 had two questions; infographic mixed Arabic and Latin digits, left a gap at the bottom and reversed the source line; carousel big numbers sat on the left.
