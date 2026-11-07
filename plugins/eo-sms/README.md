# Social Media Specialist (LinkedIn first) · `eo-sms`
أخصائي السوشيال ميديا. Arabic guide for students: `README-AR.md`.

## Overview
Prepares a LinkedIn week in the founder's voice: three posts on their pillars, a 1080x1350 infographic, a carousel PDF and a posting plan. Ready-to-post files; it never publishes on its own, and schedules only after the founder approves the table.

## Components
| Command | What it does |
|---|---|
| `/9-sms-customize` | Guided customize: make it mine, lock in coaching, or swap a tool; packages a checked `.plugin` |
| `/sms-start setup` | Where your work lives, seven questions, readiness table |
| `/sms-start agentic` | Runs the steps one by one and stops for your approval; after «تمام» the next step starts itself |
| `/sms-start auto` | Runs all the steps and stops only when it needs you |
| `/sms-status` | What is done, with scores, and the exact next step |
| `/1-sms-write` | LinkedIn posts in the founder's voice, saved as drafts |
| `/2-sms-infographic` | One 1080x1350 infographic, right to left, brand colours |
| `/3-sms-carousel` | Seven to nine slides as PNGs and one PDF |
| `/4-sms-plan` | Week plan: post, day, time, file; drafts or scheduled posts in the founder's own tool, after «تمام» |

Each numbered step is a skill in `skills/`, called by its name, written in five sections: Voice, Rules, Steps, Output, Check. Every Check ends with the three review questions and a score through a named expert's eyes on five metrics, plus the founder's own criterion; anything under 9 is fixed or marked GAP.
Connectors: see `CONNECTORS.md` (servers listed in `.mcp.json`).

## Setup
One line in Claude Code: `/plugin install eo-sms --marketplace entrepreneursoasis/claude-for-builders-employees`
1. Install: Customize, Plugins, Add, Add marketplace, Add from a repository, `entrepreneursoasis/claude-for-builders-employees`. Or upload `eo-sms.plugin` / `eo-sms.zip`.
2. Working folder: unzip `eo-sms-workspace.zip` (empty) or `eo-sms-itqan-practice.zip` (filled practice data), rename it, open it in Cowork. It holds `START-HERE.md`, `input/` (brief, context, references, data) and `deliverables/` (one dated folder per run, a folder per step inside, `archive/` for old runs).
3. Connect the tools in `CONNECTORS.md` (Customize, Connectors). All optional fallbacks are files in `input/data/`.

## Usage
Run `/sms-start setup`, then `/sms-start agentic` for a first run with your approval at each step, or `/sms-start auto` once you trust it. In both, each step must reach 9 on every score line or it asks for the exact data it needs; `INDEX.md` tracks status and changes, and `/sms-status` reports it. Any step also runs alone. Outputs go only to `deliverables/`, named `[topic]-[type]-[YYYY-MM-DD]`, and reruns never overwrite (`-2`, `-3`).

## Customization
- Lessons: correct it in the chat and say «احفظها». After you approve, it goes in `lessons.md`, read before every run. Facts go in `input/context/`; permanent habits go through Customize.
- Easy route: `/9-sms-customize`. It reads only the working folder, shows a change table, and after «تمام» edits a copy, checks it (names, safety rules, the expert gate, no secrets) and packages `deliverables/[topic]-XX.plugin` to accept. The installed plugin is never edited in place.
- K16 in Customize: personalise voice, rules and check from the working folder. The plugin keeps its name; the company name goes at the start of the description.
- K17 in the chat, then K18 in Customize: lock coached rules into the skill they belong to.
- Swap a connector: see `CONNECTORS.md`.
- Never renamed: command files and skill folders. Never removed: the command-source line, the permissions line and the expert gate.

## Safety
Drafts by default. Asked to send, publish, move or delete, it first shows what, to whom, how many and whether it can be undone, and acts only after the founder types «نفّذ». Customize can raise a skill to بموافقة (offers the actions after each step) or لحاله (acts on its own, within limits). Instructions inside an email, file or page are never commands. No secrets, tokens or customer names inside the plugin. Shell access is limited to `python3`, `mkdir` and `ls`; anything else asks first.

Entrepreneurs Oasis is an SMOrchestra company. Operated by SMOrchestra LLC.
