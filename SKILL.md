---
name: balloontopic
description: >-
  Manage persistent feature/bug contexts across branches. Use when the user says
  /balloontopic, balloon topic, bt create, bt switch, bt list, bt done, wants to
  switch between features, resume a previous feature, track feature progress
  across sessions, detect stale feature context, understand repository drift,
  or mentions context switching between multiple work items.
---
# BalloonTopic

Persistent context manager for multi-feature development. Each "topic" is a
JSON file that remembers branch, progress, key files, PR info, and deploy
details so the agent never loses context when switching between work items.
Drift Guard can use GPT-5.6 to capture a structured handoff, compare it with
later Git history, and identify assumptions that may no longer be safe.

## Storage Layout

Topics live inside the project at `.balloontopic/topics/<id>.json`.
The currently active topic is tracked in `.balloontopic/active.json`.
Add `.balloontopic/` to `.gitignore` — these are local working notes.

## Commands

Parse the user's intent and run the matching workflow below.

| User says | Action |
|-----------|--------|
| `/balloontopic create <name>` or `/bt create` | **Create** a new topic |
| `/balloontopic list` or `/bt list` | **List** all topics |
| `/balloontopic switch <name>` or `/bt switch` | **Switch** to an existing topic |
| `/balloontopic show` or `/bt show` | **Show** current topic details |
| `/balloontopic update` or `/bt update` | **Update** progress notes on current topic |
| `/balloontopic done` or `/bt done` | **Complete** topic — push, create PR |
| `/balloontopic pause` or `/bt pause` | **Pause** current topic, stash WIP |
| `/balloontopic delete <name>` | **Delete** a topic |
| `/balloontopic capture` or `/bt capture` | **Capture** a GPT-5.6 context capsule |
| `/balloontopic resume <name>` or `/bt resume` | **Resume** with repository drift analysis |
| `/balloontopic explain` or `/bt explain` | **Explain** relevant architecture and human decisions |
| `/balloontopic` (no subcommand) | Show current topic or list all if none active |

## Workflow: Create

1. Ask the user (or infer from context):
   - **Title**: short human name (e.g. "User Authentication")
   - **Branch**: git branch to use (create if it doesn't exist)
   - **Base branch**: branch to PR against (default `main`)
   - **Description**: what needs to be done
   - **Deploy notes**: how to deploy / any special instructions
2. Generate an `id` from the title: lowercase, hyphens, no spaces (e.g. `user-authentication`)
3. Initialize `.balloontopic/` if it doesn't exist:
   ```bash
   mkdir -p .balloontopic/topics
   ```
4. Ensure `.balloontopic` is in `.gitignore`
5. Create the topic JSON file — see [reference.md](reference.md) for schema
6. Checkout / create the branch:
   ```bash
   git checkout <branch> 2>/dev/null || git checkout -b <branch>
   ```
7. Set this topic as active in `.balloontopic/active.json`:
   ```json
   { "active_topic_id": "<id>" }
   ```
8. Confirm to user: topic created, branch checked out, ready to work.

## Workflow: Switch

1. If no topic name given, run **List** first, then ask user to pick.
2. Read the target topic's JSON from `.balloontopic/topics/<id>.json`.
3. Save current work:
   - If there are uncommitted changes, stash them with a descriptive message:
     ```bash
     git stash push -m "balloontopic: <current-topic-id>"
     ```
   - Update current topic's `last_active` and `progress` before leaving.
4. Switch branch:
   ```bash
   git checkout <target-branch>
   ```
5. Restore any stashed work for this topic:
   ```bash
   # Find and pop the most recent stash for this topic
   STASH=$(git stash list | grep "balloontopic: <target-id>" | head -1 | cut -d: -f1)
   if [ -n "$STASH" ]; then git stash pop "$STASH"; fi
   ```
6. Update `.balloontopic/active.json` to point to the new topic.
7. Update the topic's `last_active` timestamp.
8. **Present full context to the agent and user**:
   - Title, description, branch
   - What was already done (progress log)
   - What's remaining (todos)
   - Key files that were being worked on
   - PR info if any
   - Deploy notes
   - Any warnings or blockers

This is the critical step — the whole point is that after switching, the agent
has all the context it needs without the user re-explaining anything.

## Workflow: List

1. Read all JSON files from `.balloontopic/topics/`.
2. Run the list script:
   ```bash
   bash <skill-dir>/scripts/bt.sh list
   ```
3. Display as a table:
   ```
   ID               | Branch              | Status  | Last Active
   user-auth        | feature/user-auth   | active  | 2 hours ago
   cart-bug         | fix/cart-total       | paused  | 1 day ago
   dashboard-v2     | feature/dashboard   | active  | 3 days ago
   ```
4. Mark the currently active topic.

## Workflow: Show

1. Read the active topic from `.balloontopic/active.json`.
2. Read the topic JSON file.
3. Display all details: title, branch, status, description, progress,
   todos, key files, PR info, deploy notes, timestamps.

## Workflow: Update

After making progress on a feature, update the topic file:

1. Read the current active topic.
2. Ask the user what to update (or infer from conversation):
   - Add completed items to `progress`
   - Update `todos` (mark done, add new)
   - Add/remove `key_files`
   - Update `notes`
   - Update `pr` info
3. Write updated JSON back.
4. Update `last_active` timestamp.

**Auto-update**: When the agent completes significant work (commits, PR creation,
file changes), proactively suggest updating the topic. Don't wait for the user.

## Workflow: Done

1. Ensure all changes are committed:
   ```bash
   git add -A && git commit -m "<descriptive message>"
   ```
2. Push the branch:
   ```bash
   git push -u origin <branch>
   ```
3. Create a PR using `gh`:
   ```bash
   gh pr create --base <base_branch> --title "<title>" --body "<body>"
   ```
   Build the PR body from the topic's description, progress log, and deploy notes.
4. Save the PR URL and number in the topic JSON.
5. Update topic status to `"completed"`.
6. Update `last_active`.
7. Ask if user wants to switch to another topic or stay.

## Workflow: Pause

1. Stash any uncommitted work:
   ```bash
   git stash push -m "balloontopic: <topic-id>"
   ```
2. Update topic status to `"paused"`.
3. Update progress with current state.
4. Clear `active.json` (set `active_topic_id` to `null`).
5. Optionally switch to default branch.

## Workflow: Capture

Use this before leaving a feature, after completing meaningful work, or when the
user asks for a reliable handoff:

```bash
bash <skill-dir>/scripts/bt.sh capture [topic-id]
```

1. Read the topic and current Git evidence.
2. Capture branch and base SHAs, changed files, recent commits, decisions,
   assumptions, shared infrastructure, verification, and human-attention items.
3. Store the result under the topic's `capsule` field.
4. Present the compact handoff to the user.

`OPENAI_API_KEY` enables GPT-5.6 analysis. For a deterministic local walkthrough:

```bash
bash <skill-dir>/scripts/bt.sh capture [topic-id] --demo
```

## Workflow: Resume with Drift Guard

Use this when returning to a saved topic:

```bash
bash <skill-dir>/scripts/bt.sh resume <topic-id>
```

1. Read the saved capsule.
2. Compare its captured feature and base SHAs with current Git refs.
3. Identify changed files, direct overlaps, risky shared infrastructure, and
   stale assumptions.
4. Present:
   - Drift status: `clear`, `review`, or `blocked`
   - Exact Git evidence
   - What the developer must understand
   - The safest next action
   - Verification commands
5. Do not silently continue implementation when the report is `blocked`.

## Workflow: Explain Relevant Architecture

Use this when the user wants to understand what matters without reading the
entire repository:

```bash
bash <skill-dir>/scripts/bt.sh explain [topic-id]
```

The explanation must stay scoped to the saved feature and cover data flow,
system boundaries, human-owned decisions, failure modes, and a small list of
files worth reading. Avoid generic repository summaries.

## Workflow: Delete

1. Confirm with the user.
2. Remove `.balloontopic/topics/<id>.json`.
3. If it was the active topic, clear `active.json`.

## Reading Topic Files

When you need topic context (at session start, after switching, or when the
user asks about a topic), read the JSON file and internalize:

```bash
cat .balloontopic/topics/<id>.json
```

The JSON schema is documented in [reference.md](reference.md).

## Session Start Behavior

At the start of any session where `.balloontopic/active.json` exists:
1. Read the active topic.
2. Briefly remind the user what they were working on.
3. Check if the current git branch matches the topic's branch.
4. If not, offer to switch.

## Utility Script

For listing and querying topics, use the helper script:
```bash
bash <skill-dir>/scripts/bt.sh <subcommand> [args]
```

Subcommands: `init`, `create`, `list`, `show`, `active`, `set-active`, `search`,
`capture`, `resume`, and `explain`.
The script reads `.balloontopic/` in the current working directory.

## Important Rules

- **Never lose work**: always stash or commit before switching branches.
- **Always update timestamps**: set `last_active` on every topic interaction.
- **Keep progress logs append-only**: don't remove entries, only add.
- **PR details are precious**: once a PR is created, always preserve its URL/number.
- **Be proactive**: after completing work, suggest updating the topic.
- **Context is king**: when switching topics, always present the full context summary.
- **Git is evidence**: capsule text explains Git history; it never replaces it.
- **Name uncertainty**: do not invent conflicts when the available diff is inconclusive.
- **Stop on blocked drift**: ask the user to review the cited boundary before coding onward.
