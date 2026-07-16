# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Drift Guard context capsules generated with GPT-5.6 through the Responses API
- `bt capture` command for evidence-backed feature handoffs
- `bt resume` command for base-branch and feature-branch drift detection
- `bt explain` command for feature-scoped architecture briefings
- Deterministic `--demo` mode that works without an API key
- Unit tests covering capsule creation, drift detection, and scoped explanations
- OpenAI Build Week product page in `site/`
- Build Week implementation boundary and judging documentation

## [0.2.0] - 2026-06-02

### Added

- README screenshots: topic list, topic show, and agent context restore demo
- GitHub social preview image (`assets/social-preview.png`)
- `docs/WHY.md` — story behind BalloonTopic
- `scripts/generate_assets.py` to regenerate README visuals
- Badges and improved README layout

## [0.1.0] - 2026-06-02

### Added

- Initial BalloonTopic skill for Cursor, Claude Code, and Codex
- Topic lifecycle workflows: create, switch, list, show, update, pause, done, delete
- `scripts/bt.sh` helper for init, list, show, search, and active topic lookup
- Topic JSON schema documented in `reference.md`
- Example topic file in `examples/sample-topic.json`
