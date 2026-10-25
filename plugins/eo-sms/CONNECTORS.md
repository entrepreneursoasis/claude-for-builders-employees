# Connectors · Social Media Specialist (LinkedIn first)

## How tool references work
This plugin lists its connectors in `.mcp.json` by their public directory address only: no token, no password, no header. Each founder connects with their own account (Customize, Connectors). Nothing in the plugin can act on an account the founder has not connected.

## Connectors for this plugin
| Category | Server in `.mcp.json` | Included | Other options | Used by | What it does here |
|---|---|---|---|---|---|
| Scheduler | `metricool` | Metricool Social Media Management | Typefully, SalesMfast social planner | 4-sms-plan | Best posting times and drafts for review only, after the founder names it and confirms the account; never publishes |
| Files | `google-drive` | Google Drive | Microsoft 365 (OneDrive), files in `input/data/` | 2-sms-infographic, 3-sms-carousel | Reads the logo, brand guide and product photos |
| CRM (SalesMfast) | `salesmfast` | SalesMfast (HighLevel MCP) | None | 4-sms-plan | Creates social planner posts as drafts for review only, after the founder names it and confirms the location; never publishes |

Both are optional: with neither connected, everything works from files and the founder posts by hand.

## SalesMfast: your own token, never in the plugin
`salesmfast` points at HighLevel's MCP (`https://services.leadconnectorhq.com/mcp/`) with two header placeholders. The values are never in this plugin: each founder sets them on their own machine.
1. In SalesMfast: Settings, Private Integrations, create a token with these scopes only: View: social planner; Edit: social planner posts (drafts). Copy the token and the Location ID.
2. Set `SALESMFAST_PIT` (the token) and `SALESMFAST_LOCATION_ID` on your machine, then restart Claude.
3. Name SalesMfast in your brief or in the request: the skills never use it otherwise, and they show the location name and wait for «تمام» before the first use.
Without the two values the `salesmfast` connector simply stays off; nothing else changes.

## No connector
Not connected? Put the logo, colours and photos in `input/data/`.

## Swapping a tool
Easiest: run `/9-sms-customize` and choose «بدّل أو زيد أداة». Or by hand: Open Customize on the plugin and say which tool you use instead (for example «بستعمل Outlook بدل Gmail»). Customize finds it in the directory, shows a Connect button and updates `.mcp.json` and the skills that use it. Command names and the safety rules stay.

بالعربي: الموصّل الافتراضي يكفيك تبدأ. SalesMfast إضافة للأتمتة، وتقدر تضيف أي أداة ثانية عندها Connector من Customize.
