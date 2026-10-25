# Connectors · Data Analyst

## How tool references work
This plugin lists its connectors in `.mcp.json` by their public directory address only: no token, no password, no header. Each founder connects with their own account (Customize, Connectors). Nothing in the plugin can act on an account the founder has not connected.

## Connectors for this plugin
| Category | Server in `.mcp.json` | Included | Other options | Used by | What it does here |
|---|---|---|---|---|---|
| Files | `google-drive` | Google Drive | Files in `input/data/` | 1-da-check | Downloads the file itself (a Google Sheet is exported as xlsx), never the text summary, then the scripts read it |
| Files (Microsoft) | `microsoft-365` | Microsoft 365 (OneDrive, SharePoint) | Files in `input/data/` | 1-da-check | Finds and reads files; if it cannot hand over the file itself, the founder downloads it into `input/data/` |
| CRM (SalesMfast) | `salesmfast` | SalesMfast (HighLevel MCP) | None | 1-da-check | Reads pipeline and opportunities, saved as CSVs in one folder for the scripts |

Either connector is enough. Most founders only need one of them; files dropped in `input/data/` work with no connector at all.

## SalesMfast: your own token, never in the plugin
`salesmfast` points at HighLevel's MCP (`https://services.leadconnectorhq.com/mcp/`) with two header placeholders. The values are never in this plugin: each founder sets them on their own machine.
1. In SalesMfast: Settings, Private Integrations, create a token with these scopes only: View: contacts, opportunities, payments. Copy the token and the Location ID.
2. Set `SALESMFAST_PIT` (the token) and `SALESMFAST_LOCATION_ID` on your machine, then restart Claude.
3. Name SalesMfast in your brief or in the request: the skills never use it otherwise, and they show the location name and wait for «تمام» before the first use.
Without the two values the `salesmfast` connector simply stays off; nothing else changes.

## No connector
Not connected? Put the xlsx or CSV in `input/data/`; that is the default path.

## Swapping a tool
Easiest: run `/9-da-customize` and choose «بدّل أو زيد أداة». Or by hand: Open Customize on the plugin and say which tool you use instead (for example «بستعمل Outlook بدل Gmail»). Customize finds it in the directory, shows a Connect button and updates `.mcp.json` and the skills that use it. Command names and the safety rules stay.

بالعربي: الموصّل الافتراضي يكفيك تبدأ. SalesMfast إضافة للأتمتة، وتقدر تضيف أي أداة ثانية عندها Connector من Customize.
