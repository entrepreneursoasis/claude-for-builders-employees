# DA stress files (practice data)
Drop one file at a time into `input/data/` of the practice folder and run `/1-da-check`.

| File | What should happen |
|---|---|
| sales-semicolon.csv | Reads 4 columns (the `;` separator is detected); 2 channel spellings merged; the 0 amount flagged |
| sales-title-row.csv | Skips the title row; dates become 2026-01-03...; جدة and جده become one city; 1 duplicate removed; the return (-1) kept; blank city and 0 price flagged |
| customers-with-personal-data.csv | Name, phone and email columns dropped from every output and logged; Customer ID and City kept |
| orders-1001-ids.csv | All 3 orders kept (the `#1001` IDs are data, not comments) |
| errors-and-percent.xlsx | #DIV/0! counted as a formula error, no crash; Discount read as 10 and 15 (as Excel shows them) |
| sales-latin1.csv | One clear line: save as CSV UTF-8 |
| old-format.xls | One clear line: save as .xlsx or CSV |
| password-locked.xlsx | One clear line: remove the password and save again |
| empty.csv | One clear line: the file is empty |
A Python error message (Traceback) on any of these is a bug: report it.
