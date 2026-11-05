# Connectors · Executive Personal Assistant

## How tool references work
This plugin lists its connectors in `.mcp.json` by their public directory address only: no token, no password, no header. Each founder connects with their own account (Customize, Connectors). Nothing in the plugin can act on an account the founder has not connected.

## Connectors for this plugin
| Category | Server in `.mcp.json` | Included | Other options | Used by | What it does here |
|---|---|---|---|---|---|
| Email | `gmail` | Gmail | Microsoft 365 (Outlook) | 1-pa-triage, 2-pa-ceo-brief, 3-pa-weekly | Reads threads; saves replies as Gmail drafts when the tool allows, otherwise in `deliverables/drafts/` |
| Calendar | `google-calendar` | Google Calendar | Microsoft 365 (Outlook calendar) | 2-pa-ceo-brief, 3-pa-weekly | Reads events only; never accepts, moves or cancels |
| Files | `google-drive` | Google Drive | Microsoft 365 (OneDrive, SharePoint) | 2-pa-ceo-brief, 3-pa-weekly | Reads plans, meeting notes and budgets |
| CRM (SalesMfast) | `salesmfast` | SalesMfast (HighLevel MCP) | None | 1-pa-triage, 2-pa-ceo-brief | Reads appointments, open conversations and deals that moved or stalled |
| Files (Microsoft) | `microsoft-365` | Microsoft 365 (OneDrive, SharePoint) | Files in `input/data/` | 1-pa-triage, 2-pa-ceo-brief, 3-pa-weekly | Reads plans and notes when the work lives on SharePoint or OneDrive and the folder is not synced |
| Marketing data | `supermetrics` | Supermetrics Marketing Analytics | None | 3-pa-weekly | Optional, paid: one line of spend and results per channel, read only |

Microsoft 365 searches and reads Outlook mail and calendar but cannot create drafts, so with Outlook every reply lands in `deliverables/drafts/`.

## SalesMfast: your own token, never in the plugin
`salesmfast` points at HighLevel's MCP (`https://services.leadconnectorhq.com/mcp/`) with two header placeholders. The values are never in this plugin: each founder sets them on their own machine.
1. In SalesMfast: Settings, Private Integrations, create a token with these scopes only: View: contacts, conversations, calendars, opportunities. Copy the token and the Location ID.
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
Not connected? Export emails (`.eml`, `.mbox` or text) and the calendar (`.ics`) into `input/data/`; every skill falls back to those files.

## Swapping a tool
Easiest: run `/9-pa-customize` and choose «بدّل أو زيد أداة». Or by hand: Open Customize on the plugin and say which tool you use instead (for example «بستعمل Outlook بدل Gmail»). Customize finds it in the directory, shows a Connect button and updates `.mcp.json` and the skills that use it. Command names and the safety rules stay.

بالعربي: الموصّل الافتراضي يكفيك تبدأ. SalesMfast إضافة للأتمتة، وتقدر تضيف أي أداة ثانية عندها Connector من Customize.
