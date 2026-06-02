# Contributing to BalloonTopic

Thanks for helping improve BalloonTopic.

## Ways to contribute

- Report bugs or rough edges in real multi-feature workflows
- Suggest new commands or topic fields that would help your team
- Improve docs, examples, and agent instructions
- Add support notes for other AI coding tools

## Development setup

1. Clone the repo
2. Symlink into your Cursor skills directory:

   ```bash
   ln -s "$(pwd)" ~/.cursor/skills/balloontopic
   ```

3. In any project, run:

   ```bash
   bash scripts/bt.sh init
   ```

4. Test topic creation and listing:

   ```bash
   bash scripts/bt.sh create my-feature "My Feature" feature/my-feature main "Test topic"
   bash scripts/bt.sh list
   ```

5. To regenerate README screenshots after UI changes:

   ```bash
   pip3 install pillow
   python3 scripts/generate_assets.py
   ```

## Pull request guidelines

- Keep changes focused and small
- Update `README.md` if user-facing behavior changes
- Update `reference.md` if the topic JSON schema changes
- Update `CHANGELOG.md` under `[Unreleased]` or the next version

## Code of conduct

Be respectful, practical, and constructive. This project exists to reduce repeated context-setting for developers — keep discussions aligned with that goal.
