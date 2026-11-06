# Connectors · Executive Personal Assistant

## How tool references work
This plugin lists its connectors in `.mcp.json` by their public directory address only: no token, no password, no header. The one local entry is `salesmfast`, its own read-only server. Each founder connects with their own account (Customize, Connectors). Nothing in the plugin can act on an account the founder has not connected.

## Connectors for this plugin
| Category | Server in `.mcp.json` | Included | Other options | Used by | What it does here |
|---|---|---|---|---|---|
| Email | `gmail` | Gmail | Microsoft 365 (Outlook) | 1-pa-triage, 2-pa-ceo-brief, 3-pa-weekly | Reads threads; saves replies as Gmail drafts when the tool allows, otherwise in `deliverables/drafts/` |
| Calendar | `google-calendar` | Google Calendar | Microsoft 365 (Outlook calendar) | 2-pa-ceo-brief, 3-pa-weekly | Reads events only; never accepts, moves or cancels |
| Files | `google-drive` | Google Drive | Microsoft 365 (OneDrive, SharePoint) | 2-pa-ceo-brief, 3-pa-weekly | Reads plans, meeting notes and budgets |
| CRM (SalesMfast) | `salesmfast` | SalesMfast read-only connector, inside the plugin | Full SalesMfast MCP as a Desktop connector; files in `input/data/` | 1-pa-triage, 2-pa-ceo-brief | Reads appointments, open conversations and deals that moved or stalled |
| Files (Microsoft) | `microsoft-365` | Microsoft 365 (OneDrive, SharePoint) | Files in `input/data/` | 1-pa-triage, 2-pa-ceo-brief, 3-pa-weekly | Reads plans and notes when the work lives on SharePoint or OneDrive and the folder is not synced |
| Marketing data | `supermetrics` | Supermetrics Marketing Analytics | None | 3-pa-weekly | Optional, paid: one line of spend and results per channel, read only |

Microsoft 365 searches and reads Outlook mail and calendar but cannot create drafts, so with Outlook every reply lands in `deliverables/drafts/`.

## SalesMfast: in the plugin, read only, your own account
`salesmfast` is a small read-only server inside this plugin. It shows in the plugin's Connectors tab and runs in each session, with no sign-in page. It can read your account, pipelines, deals, contacts, conversations and appointments. It cannot create, change, delete or send anything: every request passes an allowlist first. Contact names come back masked, and emails and phone numbers are never returned. Deal and appointment titles are not returned at all. One limit: a conversation preview hides the contact's own name, but another person named inside a message can still appear.
1. In SalesMfast: Settings, Private Integrations, create a token with these scopes: View only: locations, opportunities, users, contacts, conversations, conversation messages, calendars, calendar events. Copy the token and the Location ID (Settings, Business Profile).
2. Open `salesmfast.env` at the top of your working folder, paste both, and save. The file stays on your computer: never share it, and keep the folder private. If the folder syncs to Drive or OneDrive, put the file at `~/.salesmfast/salesmfast.env` instead, so the token never reaches the cloud. Your token is never in this plugin and never goes in the chat.
3. Name SalesMfast in your brief or in the request: the skills never use it otherwise, and they show the account name and wait for «تمام» before the first use.
Nothing filled in? It simply says so, and everything else keeps working. It needs `python3` where the session runs. If it cannot reach SalesMfast, allow `services.leadconnectorhq.com` in your network settings.
Need writes, such as social planner drafts? The full SalesMfast MCP (`bash install.sh` from `https://github.com/smorchestraai-code/salesmfast-ops-mcp`, needs Node 20 and git) arrives as a Desktop connector. It is a technical step, and the skills still use only what their rules allow.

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

بالعربي: الموصّل الافتراضي يكفيك تبدأ. SalesMfast موجود جوّا الموظف، قراءة بس: عبّي `salesmfast.env` وبيشتغل. وتقدر تضيف أي أداة ثانية عندها Connector من Customize.
