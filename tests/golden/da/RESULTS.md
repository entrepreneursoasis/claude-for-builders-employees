# eo-da golden test · Itqan Engineering and Contracting

Input: `AINE-Assets/06-data/itqan-projects-data.xlsx`. Plan bar: `13-employees-v2/00-PLAN.md` section 3. Trainer key: `03-day2/s1-excel-to-dashboard-example/compute_key.py` (values in `key-itqan.json`), run live.

| Check | Plan bar | Trainer key | Plugin actual | Result |
|---|---|---|---|---|
| Exact duplicate rows (Work Orders) | 35 |  | 35 | PASS |
| Blank cities (Work Orders) | 60 |  | 60 | PASS |
| Negative quantities (Work Orders) | 8 |  | 8 | PASS |
| Zero prices (Work Orders) | 6 |  | 6 | PASS |
| Channel rows with variant spelling | 45 |  | 45 | PASS |
| Rows after cleaning | 7919 | 7919 | 7919 | PASS |
| Net revenue (AED) | 85683035 | 85683035 | 85683035 | PASS |
| Tender Portal share, first 3 months (%) | 9.2 | 9.2 | 9.2 | PASS |
| Tender Portal share, last 3 months (%) | 29.7 | 29.7 | 29.7 | PASS |
| ROAS by channel |  | {"LinkedIn": 1.43, "Tender Portal": 1.51, "Website": 2.91, "Referral": 1.99, "Exhibition": 1.88} | {"LinkedIn": 1.43, "Tender Portal": 1.51, "Website": 2.91, "Referral": 1.99, "Exhibition": 1.88} | PASS |
| ROAS above 1 on every channel | True | True | True | PASS |
| Orders per client, LinkedIn-acquired |  | 12.76 | 12.76 | PASS |
| Top service by revenue |  | SV-001 | SV-001 | PASS |
| Services under required hours |  | 11 | 11 | PASS |
| SV-001 days of cover | 15 | 15 | 15 | PASS |
| Service with the most spare hours |  | MP-003 | MP-003 | PASS |
| Dashboard total = net revenue (AED) | 85683035 | 85683035 | 85683035 | PASS |
| Cleaning log: duplicates removed | 35 |  | 35 | PASS |
| Cleaning log: city blanks filled | 60 |  | 60 | PASS |
| Cleaning log: zero prices fixed | 6 |  | 6 | PASS |
| Cleaning log: negatives kept | 8 |  | 8 | PASS |
| Dashboard in browser: revenue KPI unfiltered | 85683035 | 85683035 | 85683035 | PASS |
| Dashboard in browser: work orders KPI excludes cancellations |  | 7911 | 7911 | PASS |
| Dashboard in browser: Tender Portal filter from the link |  | 18859880 | 18859880 | PASS |
| Dashboard has no CDN script | True |  | True | PASS |
| Dashboard is RTL Arabic | True |  | False | FAIL |
| Dashboard embeds no Client ID | True |  | True | PASS |

**26 of 27 checks pass.**
