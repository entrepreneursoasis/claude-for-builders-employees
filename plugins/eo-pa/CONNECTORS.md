# Connectors · Executive Personal Assistant

## How tool references work
This plugin lists its connectors in `.mcp.json` by their public directory address only: no token, no password, no header. Each founder connects with their own account (Customize, Connectors). Nothing in the plugin can act on an account the founder has not connected.

## Connectors for this plugin
| Category | Server in `.mcp.json` | Included | Other options | Used by | What it does here |
|---|---|---|---|---|---|
| Email | `gmail` | Gmail | Microsoft 365 (Outlook) | 1-pa-triage, 2-pa-ceo-brief, 3-pa-weekly, 4-pa-meeting-prep | Reads threads; saves replies as Gmail drafts when the tool allows, otherwise in the triage step folder. The Gmail connector has no send tool, so a send stays a draft |
| Calendar | `google-calendar` | Google Calendar | Microsoft 365 (Outlook calendar) | 2-pa-ceo-brief, 3-pa-weekly, 4-pa-meeting-prep | Reads events only; never accepts, moves or cancels |
| Files | `google-drive` | Google Drive | Microsoft 365 (OneDrive, SharePoint) | 2-pa-ceo-brief, 3-pa-weekly, 4-pa-meeting-prep | Reads plans, meeting notes and budgets |
| CRM (SalesMfast) | Not in `.mcp.json` | SalesMfast MCP as a Desktop connector | Files in `input/data/` | 1-pa-triage, 2-pa-ceo-brief | Reads appointments, open conversations and deals that moved or stalled |
| Files (Microsoft) | `microsoft-365` | Microsoft 365 (OneDrive, SharePoint) | Files in `input/data/` | 1-pa-triage, 2-pa-ceo-brief, 3-pa-weekly, 4-pa-meeting-prep | Reads plans and notes when the work lives on SharePoint or OneDrive and the folder is not synced |
| Marketing data | `supermetrics` | Supermetrics Marketing Analytics | None | 3-pa-weekly | Optional, paid: one line of spend and results per channel, read only |

Microsoft 365 searches and reads Outlook mail and calendar but cannot create drafts, so with Outlook every reply lands in the triage step folder (`deliverables/<run>/1-pa-triage/`). Whether a reply can be sent depends on the tools that connector offers; the permissions line decides when.

## SalesMfast: a Desktop connector, or hardcoded by Customize
The shelf plugin lists no SalesMfast connector. Your own customized copy can: see "Hardcoding a connector you already have". SalesMfast reaches Claude through the SalesMfast MCP installed on your own computer. It then shows up as a Desktop connector, and the skills find its tools. It is not in the Connectors directory, so there is nothing to search for there.
1. Install it once. It needs Node 20 and git: clone `https://github.com/smorchestraai-code/salesmfast-ops-mcp` and run `bash install.sh`, then restart Claude. This is a technical step; skip it and use files if it is not for you.
2. The installer asks for your Private Integration token and Location ID. Create the token in SalesMfast: Settings, Private Integrations, with these scopes only: View: contacts, conversations, calendars, opportunities. The token stays in the MCP's own `.env` on your computer, never in this plugin.
3. Name SalesMfast in your brief or in the request: the skills never use it otherwise, and they show the location name and wait for «تمام» before the first use.
4. The skills read only: they use the `*-reader` tools and never an `*-updater` tool.
Not installed? Export what you need into `input/data/`; nothing else changes.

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

## Hardcoding a connector you already have
Run `/9-pa-customize` and choose «بدّل أو زيد أداة». Any https connector goes into the plugin as is. A local one, such as SalesMfast as a Desktop connector, goes in through `connect_tool.py`: the plugin gets the command, and the keys stay in `~/.claude-connectors/` on your computer, so the `.plugin` file holds no secret and works on that computer only.

بالعربي: الموصّل الافتراضي يكفيك تبدأ. SalesMfast إضافة للأتمتة عبر Desktop connector، وتقدر تضيف أي أداة ثانية عندها Connector من Customize.
