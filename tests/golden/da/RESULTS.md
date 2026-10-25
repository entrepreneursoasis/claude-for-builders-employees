# eo-da golden test · Noor Beauty

Input: `AINE-Assets/06-data/noor-beauty-data.xlsx`. Plan bar: `13-employees-v2/00-PLAN.md` section 3. Trainer key: `03-day2/s1-excel-to-dashboard-example/compute_key.py`, run live.

| Check | Plan bar | Trainer key | Plugin actual | Result |
|---|---|---|---|---|
| Exact duplicate rows (Sales) | 35 |  | 35 | PASS |
| Blank cities (Sales) | 60 |  | 60 | PASS |
| Negative quantities (Sales) | 8 |  | 8 | PASS |
| Zero prices (Sales) | 6 |  | 6 | PASS |
| Channel rows with variant spelling | 45 |  | 45 | PASS |
| Rows after cleaning | 7919 | 7919 | 7919 | PASS |
| Net revenue (AED) | 856830 | 856830 | 856830 | PASS |
| TikTok Shop share, first 3 months (%) | 9.2 | 9.2 | 9.2 | PASS |
| TikTok Shop share, last 3 months (%) | 29.7 | 29.7 | 29.7 | PASS |
| ROAS by channel |  | {"Instagram": 0.29, "TikTok Shop": 0.3, "Website": 0.58, "Noon": 0.4, "Amazon.ae": 0.38} | {"Instagram": 0.29, "TikTok Shop": 0.3, "Website": 0.58, "Noon": 0.4, "Amazon.ae": 0.38} | PASS |
| ROAS under 1 on every channel | True | True | True | PASS |
| Orders per customer, Instagram-acquired |  | 12.76 | 12.76 | PASS |
| Top SKU by revenue |  | SK-001 | SK-001 | PASS |
| Products under reorder level |  | 11 | 11 | PASS |
| SK-001 months of cover | 0.5 | 0.5 | 0.5 | PASS |
| Most overstocked SKU |  | MK-003 | MK-003 | PASS |
| Dashboard total = net revenue (AED) | 856830 | 856830 | 856830 | PASS |
| Cleaning log: duplicates removed | 35 |  | 35 | PASS |
| Cleaning log: city blanks filled | 60 |  | 60 | PASS |
| Cleaning log: zero prices fixed | 6 |  | 6 | PASS |
| Cleaning log: negatives kept | 8 |  | 8 | PASS |
| Dashboard in browser: revenue KPI unfiltered | 856830 | 856830 | 856830 | PASS |
| Dashboard in browser: orders KPI excludes returns |  | 7911 | 7911 | PASS |
| Dashboard in browser: TikTok Shop filter from the link |  | 188599 | 188599 | PASS |
| Dashboard has no CDN script | True |  | True | PASS |
| Dashboard is RTL Arabic | True |  | True | PASS |
| Dashboard embeds no Customer ID | True |  | True | PASS |

**27 of 27 checks pass.**
