# Why I Built BalloonTopic

*By [Radhakishan Jangid](https://github.com/radhakishan404)*

---

## The problem I kept hitting

I work on real products with separate backend services and frontend apps — the kind of setup where you're never on just one feature at a time.

On a typical week I might have:

- A new auth flow on `feature/user-auth`
- A dashboard rebuild on `feature/dashboard-v2`
- A cart bug on `fix/cart-total`
- A small API change waiting for review

Git handles the code isolation fine. **AI agents do not.**

Every time I switched tasks, I had the same conversation again:

> "We're on the auth branch now. We already built login and middleware. The files you care about are X, Y, Z. Deploy auth-service first. The PR is #42."

Ten minutes gone. Every switch. Every new chat. Every compaction.

---

## Chat memory is not project memory

AI coding tools are excellent at the task in front of them. But their memory is tied to the **session**, not to your **work item**.

When you:

- Open a new chat
- Switch models
- Get context compacted
- Jump to a bug and come back tomorrow

…the agent does not automatically know which branch, which files, which deploy steps, or which PR belongs to the thing you were doing.

I tried notes in Notion. Sticky context in chat titles. Copy-pasting summaries. None of it stayed attached to the branch and the workflow.

---

## The idea: one balloon per topic

I wanted something like a **floating note tied to each feature** — light, local, easy to switch, impossible to forget where you left off.

That's where the name came from: **BalloonTopic**. Each topic is a small JSON file that travels with the project but stays out of git.

When I say `/bt switch user-auth`, the agent should read that file and immediately know:

- What branch to checkout
- What we already finished
- What's still open
- Which files matter
- How we deploy
- Where the PR lives

No re-explaining. No archaeology in old chats.

---

## Why files, not a cloud service

BalloonTopic is deliberately boring infrastructure:

- **JSON files** in `.balloontopic/` — readable by humans and agents
- **Git branches** for code — nothing new to learn
- **Stash messages** tagged by topic — WIP survives switches
- **No backend** — no signup, no API key, no sync drama

If the agent can read a file, any tool can use this: Cursor, Claude Code, Codex, or whatever comes next.

---

## Who this is for

BalloonTopic is for developers who:

- Juggle multiple features in one repo or monorepo
- Use AI agents daily and hate repeating context
- Want branch switches to feel instant, not like starting over
- Ship with PRs and care about deploy notes surviving the switch

If you only ever work on one thing at a time, you might not need it.

If you're like me — four branches, three services, two frontends, one brain — it pays for itself the first time you `/bt switch` back without a recap.

---

## What's next

BalloonTopic is v0.1.0. The core loop works: create, switch, update, pause, done.

I'd love to hear how other teams use it — especially in monorepos, agency work, or open-source maintenance where context switching is constant.

If this saves you even one "let me explain where we left off" session, it did its job.

— **Radhakishan Jangid**

[GitHub](https://github.com/radhakishan404) · [Website](https://radhakishan404.is-a.dev/) · [BalloonTopic repo](https://github.com/radhakishan404/balloontopic)
