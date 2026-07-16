# Devpost Submission — BalloonTopic Drift Guard

This document contains the final copy and required answers for the OpenAI Build
Week submission.

## Project basics

**Name**

BalloonTopic Drift Guard

**Tagline**

Switch features without losing context—or trusting stale AI memory.

**Category**

Developer Tools

**Built with**

- OpenAI GPT-5.6
- OpenAI Responses API
- Codex
- Python 3
- Bash
- Git
- GitHub
- HTML
- CSS
- JavaScript
- Vercel

**Project page**

https://balloontopic-drift-guard.vercel.app

**Code repository**

https://github.com/radhakishan404/balloontopic

**Pre-Build Week baseline**

https://github.com/radhakishan404/balloontopic/releases/tag/v0.2.0

**Build Week implementation**

https://github.com/radhakishan404/balloontopic/pull/1

## Full project description

### Inspiration

Developers using AI coding agents regularly work on several features inside the
same repository. Git keeps each branch's code separate, but the AI's memory is
tied to a conversation. After switching to a hotfix or another feature, the
developer has to explain the original work again.

BalloonTopic originally solved that by attaching a local context file to every
feature. But we discovered a more dangerous problem: remembered context can
become stale. A shared schema, migration, service contract, or deployment
configuration may change while the feature is paused. An AI agent can resume
confidently using assumptions that are no longer true.

### What it does

BalloonTopic Drift Guard provides persistent, drift-aware feature memory for AI
coding agents.

`bt capture` examines the active topic and bounded Git evidence. GPT-5.6 creates
a structured context capsule containing:

- Completed work and next actions
- Decisions and assumptions
- Key and risky files
- Shared infrastructure
- Verification commands
- Details that require human understanding

`bt resume` compares the saved feature and base-branch SHAs with current Git
history. GPT-5.6 explains whether the context is still safe, needs review, or
should be blocked. Every drift finding must cite an exact changed file or commit
from the supplied evidence.

`bt explain` creates a feature-scoped architecture briefing covering data flow,
system boundaries, failure modes, human-owned decisions, and the few files worth
reading. It intentionally avoids producing a generic repository summary.

### Example

A developer captures a payment-retry feature that depends on
`shared/user_schema.py`, then switches to another task. While the payment feature
is paused, `main` migrates User IDs from integers to UUIDs.

When the developer resumes payment-retry, Drift Guard reports:

> BLOCKED — A saved feature dependency changed: shared/user_schema.py

It then explains why payment jobs depend on that contract and recommends
reviewing the schema before the AI continues.

### How we built it

Drift Guard is a local-first Python CLI backed by Git and local JSON topic files.
It records both the feature HEAD and base-branch SHA, then calculates file and
commit changes when the feature resumes.

For live analysis, it calls GPT-5.6 through the OpenAI Responses API. Each task
uses a strict JSON schema so the capsule, drift report, and architecture briefing
remain predictable and testable.

The prompts constrain GPT-5.6 to the available Git evidence and prohibit
unsupported file paths. Diff input is bounded and truncated before transmission.
API keys are read only from the environment.

The project has no backend, account system, hosted database, or cloud storage.
Topic data stays in `.balloontopic/`, which is gitignored by default.

### How Codex was used

Codex was the primary implementation partner throughout OpenAI Build Week. It
helped:

- Preserve the existing project as the `v0.2.0` pre-event release
- Scope Drift Guard to three commands rather than a large project-management app
- Design the feature/base SHA comparison model
- Implement the standard-library Python CLI
- Create strict GPT-5.6 Structured Output schemas
- Write and debug the cross-branch unit tests
- Build and review the responsive product page
- Prepare the judge demo, documentation, GitHub PR, and Vercel deployment

The main Build Week implementation was completed in one Codex task, and its
`/feedback` Session ID is included in the submission.

### Challenges

The hardest technical challenge was detecting changes that do not happen on the
paused feature branch itself. Comparing only the feature's current HEAD would
miss a shared contract changed on `main`.

We solved this by capturing two boundaries: the feature HEAD and the base-branch
SHA. On resume, Drift Guard compares both boundaries with current Git refs and
provides the resulting evidence to GPT-5.6.

Another challenge was making the product useful without encouraging developers
to trust another AI summary blindly. The final design treats Git as evidence and
the capsule only as an explanation layer.

### Accomplishments

- Detects base-branch drift while a feature remains unchanged
- Produces structured, evidence-backed GPT-5.6 reports
- Keeps feature data local and portable across AI coding agents
- Provides a complete offline demo with no API key or build step
- Clearly separates pre-event work from Build Week work
- Includes automated tests for capture, drift, architecture scope, and API shape

### What we learned

Persistent AI memory is not enough. Useful development memory must also be
versioned, evidence-backed, and able to admit when it is stale.

AI-assisted developers do not need to read every generated line, but they do
need visibility into shared contracts, migrations, security boundaries,
deployment assumptions, and other decisions that remain human-owned.

### What's next

- Detect dependency-level drift beyond direct file overlap
- Add native Codex, Cursor, and Claude Code installation packages
- Support multi-repository topics for frontend/backend features
- Generate PR handoff summaries from verified capsules
- Add configurable organizational rules for human-review boundaries

## Testing instructions for judges

No credentials are required.

### Fastest path

1. Visit https://balloontopic-drift-guard.vercel.app
2. Use the Capture, Shared change, and Resume tabs in the interactive demo.

### Complete runnable demo

```bash
git clone https://github.com/radhakishan404/balloontopic.git
cd balloontopic
python3 scripts/run_demo.py
```

Expected result: the demo captures a payment feature, changes the shared User ID
contract on `main`, then returns a `BLOCKED` drift report citing
`shared/user_schema.py`.

### Automated tests

```bash
python3 -m unittest discover -s tests -v
```

### Live GPT-5.6 analysis

```bash
export OPENAI_API_KEY="your-key"
bash scripts/bt.sh capture
bash scripts/bt.sh resume
bash scripts/bt.sh explain
```

## Developer-tool installation and platforms

### Supported platforms

- macOS
- Linux
- Windows through WSL or Git Bash

### Requirements

- Git
- Bash
- Python 3

### Install as a Cursor skill

```bash
git clone https://github.com/radhakishan404/balloontopic.git
ln -s "$(pwd)/balloontopic" ~/.cursor/skills/balloontopic
```

The same `SKILL.md` can be referenced by Codex or Claude Code. Detailed
instructions are available in the repository README.

## Required form answers

**Submitter type**

Individual — confirm before submission.

**Country of residence**

India — confirm before submission.

**Category**

Developer Tools

**Repository URL**

https://github.com/radhakishan404/balloontopic

**Project/testing URL**

https://balloontopic-drift-guard.vercel.app

**Codex `/feedback` Session ID**

019f69a7-a929-7340-bcaf-0cbf4269bc61

**Public YouTube demo**

https://youtu.be/-LeFw5UdYnY

## Demo video plan

Target duration: 2 minutes 35 seconds.

### 0:00–0:20 — Problem

Show three parallel feature branches or the product-page headline.

Voiceover:

> Developers using AI coding agents often work on several features at once. Git
> remembers each branch's code, but the AI's context lives in a conversation.
> BalloonTopic preserves feature context. Drift Guard checks whether that memory
> is still true when you return.

### 0:20–0:38 — Build Week boundary

Show the product page's before/after section and the `v0.2.0` GitHub release.

Voiceover:

> BalloonTopic existed before Build Week as a local topic manager. The original
> version is preserved as release 0.2.0. During Build Week, I used Codex to add
> GPT-5.6 context capsules, repository drift detection, architecture briefings,
> tests, and this product experience.

### 0:38–1:05 — Capture

Run:

```bash
python3 scripts/run_demo.py
```

Pause after the capture report.

Voiceover:

> Before leaving the payment feature, bt capture records the feature and base
> Git SHAs. GPT-5.6 turns the bounded Git evidence into a structured capsule:
> completed work, assumptions, risky files, verification, and what the developer
> should understand personally.

### 1:05–1:35 — Introduce drift

Show the demo changing `shared/user_schema.py` from integer IDs to UUIDs.

Voiceover:

> While payment-retry is paused, main changes a shared identity contract from
> integer IDs to UUIDs. The payment branch itself has not changed, so a normal
> branch summary would still look current.

### 1:35–2:02 — Resume and block

Show the `BLOCKED` report.

Voiceover:

> On resume, Drift Guard compares both saved Git boundaries. It detects the
> changed shared schema, cites the exact file, and blocks the stale context
> before the coding agent continues. With a live API key, GPT-5.6 reasons about
> the consequence through a strict Structured Output schema.

### 2:02–2:25 — Explain and testing

Show `bt explain`, the four passing tests, and the product page.

Voiceover:

> bt explain shows only the architecture relevant to this feature: boundaries,
> failure modes, human-owned decisions, and files worth reading. Judges can run
> the entire scenario offline without an API key, and the repository includes
> automated tests plus a public interactive demo.

### 2:25–2:35 — Closing

Voiceover:

> BalloonTopic Drift Guard: switch features without losing context—or trusting
> stale AI memory.

## Recording checklist

- Public YouTube visibility
- Under three minutes
- Spoken audio throughout
- Explicitly say how Codex was used
- Explicitly say how GPT-5.6 is used
- Show the project actually working
- Show the `v0.2.0` pre-Build Week boundary
- Do not use copyrighted background music
