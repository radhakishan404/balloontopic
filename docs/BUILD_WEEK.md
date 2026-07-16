# BalloonTopic Drift Guard — OpenAI Build Week

## Submission category

**Developer Tools**

**Product page:** [balloontopic-drift-guard.vercel.app](https://balloontopic-drift-guard.vercel.app)

## One-line pitch

Switch features without losing context—or trusting stale AI memory.

## The problem

Git branches isolate code, but AI coding conversations isolate memory. Existing
BalloonTopic topics preserved a developer's feature notes across sessions. Those
notes could still become stale when a shared schema, service, migration, or
deployment configuration changed elsewhere in the repository.

Drift Guard makes saved context verifiable.

## What existed before Build Week

The pre-hackathon project is permanently preserved as
[`v0.2.0`](https://github.com/radhakishan404/balloontopic/releases/tag/v0.2.0).

It included:

- The BalloonTopic agent skill
- Local JSON topic storage
- Branch, progress, TODO, key-file, deployment, and PR context
- Agent-directed create, switch, update, pause, and done workflows
- Basic shell commands for initializing, listing, showing, and searching topics
- Documentation and generated README visuals

## What was built during Build Week

All work after the `v0.2.0` tag is part of the Build Week extension:

1. **GPT-5.6 context capsules**
   - `bt capture` sends bounded Git and topic evidence to the OpenAI Responses API.
   - Structured Outputs produce decisions, assumptions, key files, shared
     infrastructure, human-attention items, and verification steps.

2. **Repository drift detection**
   - Captures both the feature HEAD and its base-branch SHA.
   - On resume, compares saved SHAs with current Git refs.
   - Identifies direct overlaps and risky shared files.
   - GPT-5.6 explains the consequence using exact Git evidence.

3. **Feature-scoped understanding**
   - `bt explain` avoids a generic repository summary.
   - It focuses on data flow, relevant boundaries, failure modes, human-owned
     decisions, and the few files worth reading.

4. **Offline judge demo**
   - Every new command accepts `--demo`.
   - Demo mode uses deterministic local Git analysis and requires no account,
     backend, network request, or API key.

5. **Product experience**
   - A responsive static product page demonstrates Capture → Shared change →
     Resume as one interactive flow.

## How GPT-5.6 is used

The CLI calls the OpenAI Responses API with the `gpt-5.6` model alias and strict
JSON schemas. GPT-5.6 is responsible for:

- Condensing raw Git evidence into a useful context capsule
- Reasoning about whether repository changes invalidate saved assumptions
- Explaining architectural consequences without overwhelming the developer
- Separating routine agent context from decisions requiring human review

The prompts explicitly require evidence and prohibit unsupported file paths.

## How Codex was used

Codex was used throughout the Build Week implementation to:

- Inspect and preserve the existing repository baseline
- Define the new product scope and Git-based drift model
- Implement the Python CLI and strict Structured Output schemas
- Add unit tests and diagnose the first cross-branch fixture failure
- Design and implement the responsive product page
- Review the installation, demo, documentation, and deployment workflow

The final submission will include the `/feedback` Session ID for this build task.

## Demo story

1. Capture a `payment-retry` feature that depends on `shared/user_schema.py`.
2. Change the shared User ID type on `main`.
3. Resume `payment-retry`.
4. Drift Guard reports a blocked context, cites the changed shared schema, and
   tells the developer what must be understood before the AI continues.

## Judge-friendly commands

```bash
python3 -m unittest discover -s tests -v
python3 scripts/run_demo.py

# Individual command workflow:
bash scripts/bt.sh init
bash scripts/bt.sh create payment-retry \
  "Payment Retry" feature/payment-retry main \
  "Retry failed payments using the shared user identifier"

bash scripts/bt.sh capture payment-retry --demo
bash scripts/bt.sh resume payment-retry --demo
bash scripts/bt.sh explain payment-retry --demo
```

For live GPT-5.6 analysis:

```bash
export OPENAI_API_KEY="..."
bash scripts/bt.sh capture payment-retry
```

## Privacy and safety choices

- Topic data remains local and is gitignored by default.
- Only bounded topic and Git evidence is sent to OpenAI.
- Diff input is truncated before the request to avoid uncontrolled context size.
- API keys are read from the environment and are never stored by BalloonTopic.
- The CLI stops with an explicit message when no key is available.
- Demo mode never makes a network request.
