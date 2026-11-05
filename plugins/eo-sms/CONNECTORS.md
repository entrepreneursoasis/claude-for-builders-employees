# Connectors · Social Media Specialist (LinkedIn first)

## How tool references work
This plugin lists its connectors in `.mcp.json` by their public directory address only: no token, no password, no header. Each founder connects with their own account (Customize, Connectors). Nothing in the plugin can act on an account the founder has not connected.

## Connectors for this plugin
| Category | Server in `.mcp.json` | Included | Other options | Used by | What it does here |
|---|---|---|---|---|---|
| Scheduler | `metricool` | Metricool Social Media Management | Typefully, SalesMfast social planner | 4-sms-plan | Best posting times and drafts for review only, after the founder names it and confirms the account; never publishes |
| Files | `google-drive` | Google Drive | Microsoft 365 (OneDrive), files in `input/data/` | 2-sms-infographic, 3-sms-carousel | Reads the logo, brand guide and product photos |
| CRM (SalesMfast) | `salesmfast` | SalesMfast (HighLevel MCP) | None | 4-sms-plan | Creates social planner posts as drafts for review only, after the founder names it and confirms the location; never publishes |
| Files (Microsoft) | `microsoft-365` | Microsoft 365 (OneDrive, SharePoint) | Files in `input/data/` | 2-sms-infographic, 3-sms-carousel | Reads the logo and brand files when they live on SharePoint or OneDrive and the folder is not synced |
| Marketing data | `supermetrics` | Supermetrics Marketing Analytics | None | 4-sms-plan | Optional, paid: last 30 days of post performance, read only |

All are optional: with none connected, everything works from files and the founder posts by hand.

## SalesMfast: your own token, never in the plugin
`salesmfast` points at HighLevel's MCP (`https://services.leadconnectorhq.com/mcp/`) with two header placeholders. The values are never in this plugin: each founder sets them on their own machine.
1. In SalesMfast: Settings, Private Integrations, create a token with these scopes only: View: social planner; Edit: social planner posts (drafts). Copy the token and the Location ID.
2. Set `SALESMFAST_PIT` (the token) and `SALESMFAST_LOCATION_ID` on your machine, then restart Claude.
3. Name SalesMfast in your brief or in the request: the skills never use it otherwise, and they show the location name and wait for «تمام» before the first use.
Without the two values the `salesmfast` connector simply stays off; nothing else changes.

## Supermetrics: optional, paid, read only
`supermetrics` is the Supermetrics Marketing Analytics connector (`https://mcp.supermetrics.com/mcp`). It brings ad and social numbers from Google Ads, Meta, TikTok, LinkedIn and more.
1. It needs a paid Supermetrics plan that includes AI Chats, with your ad accounts already connected there. Connecting without a plan still works, but every data call answers `LICENSE_NOT_FOUND`: the skill says so in one line and carries on without it.
2. Name Supermetrics in your brief or in the request: the skills never use it otherwise, and they show the account and wait for «تمام» before the first use.
3. The skills may only read: `data_query`, `get_async_query_results`, `data_source_discovery`, `accounts_discovery`, `field_discovery`, `supermetrics_guide`, `get_user_and_team`.
The connector can also change campaigns and publish posts (`manage_campaign`, `manage_social_media`). The skills are forbidden from using those, but this is a written rule, not a technical block: keep tool approval on, and refuse any request to run them.

## No connector
Not connected? Put the logo, colours and photos in `input/data/`.

## Swapping a tool
Easiest: run `/9-sms-customize` and choose «بدّل أو زيد أداة». Or by hand: Open Customize on the plugin and say which tool you use instead (for example «بستعمل Outlook بدل Gmail»). Customize finds it in the directory, shows a Connect button and updates `.mcp.json` and the skills that use it. Command names and the safety rules stay.

بالعربي: الموصّل الافتراضي يكفيك تبدأ. SalesMfast إضافة للأتمتة، وتقدر تضيف أي أداة ثانية عندها Connector من Customize.
