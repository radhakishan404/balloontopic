# BalloonTopic

<p align="center">
  <img src="assets/social-preview.png" alt="BalloonTopic — persistent context for multi-feature AI development" width="100%" />
</p>

<p align="center">
  <strong>Persistent context for multi-feature development with AI coding agents.</strong><br/>
  Stop re-explaining your feature every time you switch branches, fix a bug, or open a new chat.
</p>

<p align="center">
  <a href="https://github.com/radhakishan404/balloontopic/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT" /></a>
  <a href="https://github.com/radhakishan404/balloontopic/stargazers"><img src="https://img.shields.io/github/stars/radhakishan404/balloontopic?style=social" alt="GitHub stars" /></a>
  <a href="https://github.com/radhakishan404"><img src="https://img.shields.io/badge/by-radhakishan404-181717?logo=github&logoColor=white" alt="Author" /></a>
</p>

<p align="center">
  Works with <strong>Cursor</strong> · <strong>Claude Code</strong> · <strong>Codex</strong>
</p>

<p align="center">
  <a href="https://balloontopic-drift-guard.vercel.app"><strong>View the Drift Guard product demo →</strong></a>
</p>

---

BalloonTopic saves each feature or bug as a **topic** — a local JSON file with branch, progress, key files, deploy notes, and PR details. When you switch back, your agent reads the topic and picks up exactly where you left off.

## New for OpenAI Build Week: Drift Guard

Saved context is useful until the repository changes underneath it.

Drift Guard adds three focused commands:

```bash
bash scripts/bt.sh capture        # Create a GPT-5.6 context capsule
bash scripts/bt.sh resume <id>    # Check whether saved context became stale
bash scripts/bt.sh explain <id>   # Understand the architecture that matters
```

Before leaving a feature, `capture` records its Git boundary and uses GPT-5.6 to
extract decisions, assumptions, shared infrastructure, human-attention items,
and verification commands. When you return, `resume` compares the saved feature
and base-branch SHAs with current Git history.

```text
× Payment Retry restored from its context capsule.
  Status: BLOCKED

REPOSITORY DRIFT
  × A saved feature dependency changed: shared/user_schema.py

YOU MUST UNDERSTAND
  • Payment jobs depend on the shared User contract.
  • Existing retry payloads still contain integer IDs.

RECOMMENDED NEXT ACTION
  Review shared/user_schema.py before continuing.
```

No API key yet? Every Drift Guard command supports `--demo` for a deterministic,
offline walkthrough.

The original project is preserved as
[`v0.2.0`](https://github.com/radhakishan404/balloontopic/releases/tag/v0.2.0).
See [the Build Week implementation notes](docs/BUILD_WEEK.md) for a precise
before/after boundary.

Created by [Radhakishan Jangid](https://github.com/radhakishan404) after hitting the same wall while juggling multiple features across backend and frontend repos.

> **Read the story:** [Why I Built BalloonTopic](docs/WHY.md)

---

## The problem

If you work on monorepos or multi-service apps, you probably know this loop:

1. Start feature A on `feature/user-auth`
2. Switch to feature B on `feature/dashboard`
3. Get pulled into a hotfix on `fix/cart-total`
4. Come back to feature A and spend 10 minutes telling the AI:
   - which branch you're on
   - what you already built
   - which files matter
   - how you deploy it
   - where the PR is

**Chat memory is session-scoped. Git branches are not. BalloonTopic bridges that gap.**

It does not replace git. It gives your AI agent a durable, structured memory layer tied to each branch and work item.

---

## See it in action

### List all your topics

<p align="center">
  <img src="assets/demo-list.png" alt="Terminal showing bt.sh list with three active topics" width="92%" />
</p>

### Inspect a topic's full context

<p align="center">
  <img src="assets/demo-show.png" alt="Terminal showing bt.sh show user-auth topic details" width="92%" />
</p>

### Switch back — agent remembers everything

<p align="center">
  <img src="assets/demo-switch.png" alt="Cursor agent chat restoring full context after bt switch user-auth" width="92%" />
</p>

No re-explaining. No digging through old chats. The topic file is the source of truth.

---

## What BalloonTopic remembers

Each topic stores:

| Field | Purpose |
|-------|---------|
| `branch` / `base_branch` | Git workflow context |
| `description` | What you're building or fixing |
| `progress` | Append-only log of completed work |
| `todos` | What's left |
| `key_files` | Files the agent should focus on |
| `notes` | Decisions, gotchas, env vars |
| `deploy_notes` | How to ship it |
| `pr` | PR URL, number, status, reviewers |

Topics live in your project at `.balloontopic/topics/<id>.json` (gitignored). The skill itself installs once globally.

See [reference.md](reference.md) for the full JSON schema and [examples/sample-topic.json](examples/sample-topic.json) for a real example.

---

## Quick start

### 1. Install the skill

**Cursor (recommended)**

```bash
git clone https://github.com/radhakishan404/balloontopic.git
ln -s "$(pwd)/balloontopic" ~/.cursor/skills/balloontopic
```

**Claude Code** — add to `~/.claude/CLAUDE.md` or your project `CLAUDE.md`:

```markdown
When I say /balloontopic or /bt, read ~/.cursor/skills/balloontopic/SKILL.md and follow it.
Topic data is stored in .balloontopic/ in the project root.
```

**OpenAI Codex** — add to your agent instructions:

```markdown
Read ~/.cursor/skills/balloontopic/SKILL.md for /bt commands.
Use .balloontopic/ in the project for persistent feature context.
```

### 2. Initialize in a project

```bash
cd your-project
bash ~/.cursor/skills/balloontopic/scripts/bt.sh init
```

### 3. Use it in chat

```
/bt create              Start a new feature topic
/bt list                See all topics
/bt switch user-auth    Switch back with full context restored
/bt update              Save progress
/bt done                Push, open PR, mark complete
/bt pause               Stash WIP and park the topic
```

### 4. Capture and verify context

For live GPT-5.6 analysis:

```bash
export OPENAI_API_KEY="your-key"
bash scripts/bt.sh capture
bash scripts/bt.sh resume
bash scripts/bt.sh explain
```

For the offline demo:

```bash
python3 scripts/run_demo.py

# Or run individual commands in your own repository:
bash scripts/bt.sh capture --demo
bash scripts/bt.sh resume --demo
bash scripts/bt.sh explain --demo
```

---

## Example workflow

```
You: /bt create
Agent: What feature are you working on?
You: User auth — branch feature/user-auth, PR against main

  → Creates .balloontopic/topics/user-auth.json
  → Checks out feature/user-auth

You: (implement login, middleware, frontend form)

You: /bt pause
  → Stashes WIP, saves progress

You: /bt create
You: Fix cart total bug — branch fix/cart-total

  → New topic, new branch, you fix the bug

You: /bt switch user-auth
  → Stashes cart work
  → Switches to feature/user-auth
  → Restores your stash
  → Agent: "Welcome back. Login endpoint and JWT middleware are done.
     Still TODO: refresh tokens, tests, password reset.
     Key files: auth-service/.../login.ts, awm_frontend/.../Login.tsx"

You: /bt done
  → Commits, pushes, creates PR, saves PR URL in topic file
```

---

## Commands

| Command | What it does |
|---------|--------------|
| `/bt create` | Create a topic, checkout branch, set active |
| `/bt list` | List all topics with status and last active time |
| `/bt switch <id>` | Switch topic + branch, restore context and stash |
| `/bt show` | Show full details of the active topic |
| `/bt update` | Update progress, todos, key files, notes |
| `/bt done` | Commit, push, create PR, mark topic completed |
| `/bt pause` | Stash WIP, pause topic, clear active pointer |
| `/bt delete <id>` | Remove a topic (with confirmation) |
| `/bt capture [id]` | Save a GPT-5.6 context capsule with Git evidence |
| `/bt resume [id]` | Detect feature and base-branch drift |
| `/bt explain [id]` | Explain relevant boundaries and human decisions |

Aliases: `/balloontopic`, `/balloontopic switch`, etc.

---

## How it works

```mermaid
flowchart LR
  A[You: /bt create] --> B[Topic JSON file]
  B --> C[Git branch checkout]
  C --> D[Work with AI agent]
  D --> E[/bt capture]
  E --> B
  D --> F[/bt switch other-topic]
  F --> G[Stash current WIP]
  G --> H[Repository changes]
  H --> I[/bt resume]
  I --> J[Drift-aware briefing]
```

**Memory lives in files, not in the chat. Git remains the evidence.** Any agent
session can read `.balloontopic/topics/user-auth.json`, while Drift Guard checks
whether that saved explanation still matches the repository.

---

## Repository layout

```
balloontopic/
├── SKILL.md                 # Agent instructions (core of the project)
├── reference.md             # Topic JSON schema
├── docs/
│   ├── WHY.md               # Why I built BalloonTopic
│   └── BUILD_WEEK.md        # Pre-existing vs Build Week implementation
├── assets/                  # README screenshots & social preview
├── scripts/
│   ├── bt.sh                # CLI helper: init, list, show, search
│   ├── bt.py                # Drift Guard + GPT-5.6 Responses API
│   ├── run_demo.py          # Complete no-key drift walkthrough
│   └── generate_assets.py   # Regenerate README screenshots
├── site/                    # Static Build Week product page
├── tests/                   # Drift Guard unit tests
├── examples/
│   └── sample-topic.json    # Example topic file
├── README.md
├── CONTRIBUTING.md
├── CHANGELOG.md
└── LICENSE

# Created inside projects that use BalloonTopic:
your-project/
└── .balloontopic/           # gitignored
    ├── active.json
    └── topics/
        ├── user-auth.json
        └── cart-bug.json
```

---

## CLI helper

You can also use the shell script directly:

```bash
bash scripts/bt.sh init
bash scripts/bt.sh create user-auth "User Authentication" feature/user-auth main "Implement JWT auth"
bash scripts/bt.sh list
bash scripts/bt.sh show user-auth
bash scripts/bt.sh search auth
bash scripts/bt.sh active
bash scripts/bt.sh capture --demo
bash scripts/bt.sh resume user-auth --demo
bash scripts/bt.sh explain user-auth --demo
```

Requires `python3` (standard library only — no pip packages). Live analysis uses
the OpenAI Responses API and defaults to `gpt-5.6`. Set `BALLOONTOPIC_MODEL` to
override the model.

### Supported platforms

- macOS
- Linux
- Windows through WSL or Git Bash

BalloonTopic requires Git, Bash, and Python 3. The Drift Guard Python CLI itself
uses only the standard library.

### Judge testing

The complete drift scenario runs without an account, build step, backend, or API
key:

```bash
git clone https://github.com/radhakishan404/balloontopic.git
cd balloontopic
python3 scripts/run_demo.py
```

The demo creates a temporary repository, captures a payment feature, changes a
shared identity contract on `main`, and verifies that `bt resume` blocks the
stale context with exact Git evidence.

Run the automated tests with:

```bash
python3 -m unittest discover -s tests -v
```

---

## Supported tools

| Tool | Support | How |
|------|---------|-----|
| **Cursor** | Full | Install as skill in `~/.cursor/skills/balloontopic` |
| **Claude Code** | Full | Point `CLAUDE.md` at `SKILL.md` |
| **OpenAI Codex** | Full | Add skill instructions to agent config |
| **Other agents** | Partial | Any agent that can read markdown + JSON files |

---

## Design principles

- **File-based memory** — survives new chats, compactions, and model switches
- **Git-native** — branches, stashes, PRs; no new VCS
- **Per-project topics** — each repo owns its `.balloontopic/` data
- **Append-only progress** — you don't lose history when updating
- **Zero backend** — no accounts or hosted database; API keys stay in your environment
- **Evidence before confidence** — drift reports cite Git files and commits
- **Human attention stays visible** — important boundaries are not buried in generated code

---

## How Codex and GPT-5.6 were used

Codex was the primary implementation partner for the Build Week extension. It
helped scope the smallest useful product, preserve the pre-hackathon `v0.2.0`
baseline, design the base-branch drift model, implement the Python CLI, diagnose
the cross-branch test fixture, create the interactive product page, review the
desktop and mobile experience, and complete the Vercel and GitHub workflows.

GPT-5.6 is part of the product itself. Drift Guard calls the OpenAI Responses API
with strict Structured Output schemas to:

- Turn bounded topic and Git evidence into a context capsule
- Identify stale assumptions after repository changes
- Explain architectural consequences with cited file evidence
- Separate routine agent context from decisions requiring human review

The Build Week work is auditable through the commits after the
[`v0.2.0`](https://github.com/radhakishan404/balloontopic/releases/tag/v0.2.0)
tag and the merged [Build Week pull request](https://github.com/radhakishan404/balloontopic/pull/1).
See [docs/BUILD_WEEK.md](docs/BUILD_WEEK.md) for the complete before/after record.

---

## FAQ

**Does BalloonTopic replace git branches?**
No. Branches isolate code. BalloonTopic isolates *context* — what the agent needs to know about each branch.

**Should I commit `.balloontopic/`?**
No. It's local working state (like `.vscode/` user settings). The skill adds it to `.gitignore` automatically.

**Can I use this across multiple repos?**
Yes. Install the skill once globally. Each project gets its own `.balloontopic/` folder.

**What if I have 10 features in flight?**
Run `/bt list` or `bt.sh list`, then `/bt switch <id>`. Each switch restores that topic's full context.

**Does Drift Guard upload my whole repository?**
No. It sends a bounded topic record, recent Git metadata, changed-file lists,
and a truncated diff. Topic files remain local and gitignored.

**Can judges or teammates try it without an API key?**
Yes. Add `--demo` to `capture`, `resume`, or `explain`. Demo mode uses local Git
evidence and makes no network request.

**Is this entirely new work?**
The original BalloonTopic implementation predates OpenAI Build Week and is
preserved as `v0.2.0`. Drift Guard, the GPT-5.6 integration, tests, and product
page were added afterward and are documented in `docs/BUILD_WEEK.md`.

**How do I regenerate README screenshots?**
```bash
pip3 install pillow
python3 scripts/generate_assets.py
```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Bug reports and feature ideas welcome.

---

## Author

**Radhakishan Jangid** — [GitHub](https://github.com/radhakishan404) · [Website](https://radhakishan404.is-a.dev/)

Building practical tools for real-world development — [SSHipIt](https://github.com/radhakishan404/sshipit), [MacEdits](https://github.com/radhakishan404/MacEdits), [notch-prompter](https://github.com/radhakishan404/notch-prompter), and now BalloonTopic.

---

## License

MIT — see [LICENSE](LICENSE).
