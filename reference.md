# BalloonTopic Reference

## Topic JSON Schema

Each topic is stored at `.balloontopic/topics/<id>.json`.

```json
{
  "id": "user-authentication",
  "title": "User Authentication Feature",
  "branch": "feature/user-auth",
  "base_branch": "main",
  "status": "active",
  "created_at": "2025-06-01T10:00:00Z",
  "last_active": "2025-06-01T14:30:00Z",
  "description": "Implement JWT-based user authentication with login, signup, and token refresh",
  "progress": [
    "Created login API endpoint at /api/auth/login",
    "Added JWT middleware for protected routes",
    "Built signup form in frontend"
  ],
  "todos": [
    { "text": "Add refresh token logic", "done": false },
    { "text": "Write unit tests for auth middleware", "done": false },
    { "text": "Add password reset flow", "done": false }
  ],
  "key_files": [
    "services/auth-service/src/routes/login.ts",
    "services/auth-service/src/middleware/jwt.ts",
    "awm_frontend/src/pages/Login.tsx",
    "awm_frontend/src/hooks/useAuth.ts"
  ],
  "notes": "Using bcrypt for password hashing. JWT secret is in .env. Token expiry is 15 minutes with 7-day refresh token.",
  "deploy_notes": "Deploy auth-service first, then frontend. Needs AUTH_JWT_SECRET env var in staging.",
  "pr": {
    "url": "https://github.com/org/repo/pull/42",
    "number": 42,
    "status": "open",
    "reviewers": ["teammate1"],
    "created_at": "2025-06-01T14:00:00Z"
  },
  "capsule": {
    "version": 1,
    "captured_at": "2026-07-16T10:00:00Z",
    "generated_by": "gpt-5.6",
    "head_sha": "4d3f09a...",
    "base_sha": "19a8d71...",
    "branch": "feature/user-auth",
    "summary": "JWT authentication is implemented through login and middleware.",
    "completed": ["Created login endpoint", "Added JWT middleware"],
    "next_actions": ["Add refresh-token integration coverage"],
    "key_files": ["services/auth/login.ts"],
    "decisions": ["Access tokens expire after 15 minutes"],
    "assumptions": ["The shared User ID remains an integer"],
    "must_understand": ["Refresh-token rotation is a security boundary"],
    "infrastructure": ["AUTH_JWT_SECRET is required in staging"],
    "verification": ["npm test -- auth"],
    "risk_files": ["services/shared/user.ts"]
  }
}
```

## Field Reference

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | yes | URL-safe identifier, auto-generated from title |
| `title` | string | yes | Human-readable name |
| `branch` | string | yes | Git branch for this work |
| `base_branch` | string | yes | Branch to PR against (default: `main`) |
| `status` | string | yes | `active`, `paused`, or `completed` |
| `created_at` | ISO 8601 | yes | When the topic was created |
| `last_active` | ISO 8601 | yes | Last time work was done on this topic |
| `description` | string | yes | What needs to be done |
| `progress` | string[] | yes | Append-only log of completed work |
| `todos` | object[] | yes | `{ "text": string, "done": boolean }` |
| `key_files` | string[] | yes | Files central to this feature |
| `notes` | string | no | Technical notes, decisions, gotchas |
| `deploy_notes` | string | no | How to deploy, env vars needed, order of operations |
| `pr` | object\|null | no | PR details once created |
| `capsule` | object\|null | no | Drift-aware GPT-5.6 handoff with captured Git SHAs |

## Context Capsule

`bt capture` stores a capsule inside the topic. The capsule is not a replacement
for Git history. It records the Git evidence boundary and adds a structured
explanation of:

- Completed work and next actions
- Important files and decisions
- Assumptions that could become stale
- Shared infrastructure and risky files
- What a developer should understand personally
- Commands that verify the feature

`bt resume` compares `head_sha` and `base_sha` with the current repository. This
lets it detect both changes made directly on the feature branch and changes made
to the base branch while the topic was paused.

## Active Topic File

`.balloontopic/active.json` tracks which topic is currently being worked on:

```json
{
  "active_topic_id": "user-authentication"
}
```

Set to `null` when no topic is active.

## Status Transitions

```
create --> active
active --> paused   (bt pause: stash work, clear active)
active --> completed (bt done: push, create PR)
paused --> active   (bt switch: restore stash, set active)
completed --> active (bt switch: reopen if needed)
```

## Example: Full Lifecycle

```
User: /bt create
  -> creates topic JSON, checks out branch, sets active

User: (works on feature, makes commits)

User: /bt update
  -> agent updates progress[], todos[], key_files[]

User: /bt pause
  -> stashes WIP, marks paused, clears active

User: /bt create (new topic)
  -> creates second topic, switches branch

User: /bt switch user-authentication
  -> stashes current work, switches branch, pops stash,
     presents full context of where user left off

User: /bt done
  -> commits, pushes, creates PR, saves PR URL, marks completed
```

## Multi-Project Usage

BalloonTopic stores data per-project in each project's `.balloontopic/` dir.
The skill itself is installed globally at `~/.cursor/skills/balloontopic/`.
Each project has its own independent set of topics.
