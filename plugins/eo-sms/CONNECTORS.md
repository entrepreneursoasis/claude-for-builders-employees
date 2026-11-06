# Connectors · Social Media Specialist (LinkedIn first)

## How tool references work
This plugin lists its connectors in `.mcp.json` by their public directory address only: no token, no password, no header. Each founder connects with their own account (Customize, Connectors). Nothing in the plugin can act on an account the founder has not connected.

## Connectors for this plugin
| Category | Server in `.mcp.json` | Included | Other options | Used by | What it does here |
|---|---|---|---|---|---|
| Scheduler | `metricool` | Metricool Social Media Management | Typefully, SalesMfast social planner | 4-sms-plan | Best posting times, then drafts or scheduled posts after the founder names it and approves the table; never publishes at once |
| Files | `google-drive` | Google Drive | Microsoft 365 (OneDrive), files in `input/data/` | 2-sms-infographic, 3-sms-carousel | Reads the logo, brand guide and product photos |
| CRM (SalesMfast) | Not in `.mcp.json` | SalesMfast MCP as a Desktop connector | Files in `input/data/` | 4-sms-plan | Creates social planner posts as drafts or scheduled posts after the founder names it and approves the table; never publishes at once |
| Files (Microsoft) | `microsoft-365` | Microsoft 365 (OneDrive, SharePoint) | Files in `input/data/` | 2-sms-infographic, 3-sms-carousel | Reads the logo and brand files when they live on SharePoint or OneDrive and the folder is not synced |
| Marketing data | `supermetrics` | Supermetrics Marketing Analytics | None | 4-sms-plan | Optional, paid: last 30 days of post performance, read only |

All are optional: with none connected, everything works from files and the founder posts by hand.

## SalesMfast: a Desktop connector, or hardcoded by Customize
The shelf plugin lists no SalesMfast connector. Your own customized copy can: see "Hardcoding a connector you already have". SalesMfast reaches Claude through the SalesMfast MCP installed on your own computer. It then shows up as a Desktop connector, and the skills find its tools. It is not in the Connectors directory, so there is nothing to search for there.
1. Install it once. It needs Node 20 and git: clone `https://github.com/smorchestraai-code/salesmfast-ops-mcp` and run `bash install.sh`, then restart Claude. This is a technical step; skip it and use files if it is not for you.
2. The installer asks for your Private Integration token and Location ID. Create the token in SalesMfast: Settings, Private Integrations, with these scopes only: View: social planner; Edit: social planner posts. The token stays in the MCP's own `.env` on your computer, never in this plugin.
3. Name SalesMfast in your brief or in the request: the skills never use it otherwise, and they show the location name and wait for «تمام» before the first use.
4. The skill creates drafts or scheduled posts behind its «تمام» table, and never publishes at once.

**Known SalesMfast social planner issues:**
- `get-accounts` can return 0 accounts while the app shows them connected. Check LinkedIn is connected in the planner and the token has the social planner accounts and posts scopes. Until then the plan stays in the file.
- The `status` value and the schedule field come from the API documentation and have not been tried through this connector. The first create shows you the exact request, and the skill reads the post back to confirm its state.
Not installed? Export what you need into `input/data/`; nothing else changes.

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

## Hardcoding a connector you already have
Run `/9-sms-customize` and choose «بدّل أو زيد أداة». Any https connector goes into the plugin as is. A local one, such as SalesMfast as a Desktop connector, goes in through `connect_tool.py`: the plugin gets the command, and the keys stay in `~/.claude-connectors/` on your computer, so the `.plugin` file holds no secret and works on that computer only.

بالعربي: الموصّل الافتراضي يكفيك تبدأ. SalesMfast إضافة للأتمتة عبر Desktop connector، وتقدر تضيف أي أداة ثانية عندها Connector من Customize.
