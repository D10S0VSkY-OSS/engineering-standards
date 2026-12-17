# Engineering standards for people and coding agents

Architecture and quality rules for any project: modular monolith, pragmatic DDD, hexagonal
architecture, Feature-Sliced Design and Atomic Design.

- `AGENTS.md` holds the rules. Agents read them, but can still skip them.
- `templates/` holds checks for Python and TypeScript that fail when a rule is broken.

Fork it and change what does not fit your team.

## Use the rules in every Claude Code session

```bash
git clone https://github.com/D10S0VSkY-OSS/engineering-standards ~/engineering-standards
mkdir -p ~/.claude
echo '@~/engineering-standards/AGENTS.md' >> ~/.claude/CLAUDE.md
```

Run `/memory` in a new session to check that the file is loaded.
To update: `git -C ~/engineering-standards pull`.

## Use the rules with other agents

Copy `AGENTS.md` to the root of your repository. Many coding agents read that file.

## Enforce the rules in a repository

The templates assume a Python service in `backend/` and a web app in `web/`. Use only the ones
you need.

1. Copy `AGENTS.md` to the root and link it: `ln -s AGENTS.md CLAUDE.md`. If the repository
   already has one, merge them instead of overwriting it.
2. Merge `templates/pyproject.toml` into `backend/pyproject.toml`. Replace `demo`, `billing`
   and `orders` with your app and its contexts.
3. Copy `test_architecture.py` to `backend/tests/architecture/` and replace `demo`.
4. Copy `steiger.config.ts` to `web/` and run
   `bun add -d steiger @feature-sliced/steiger-plugin`.
5. Copy `Makefile`, or add its targets to yours. The web app needs the `lint`, `compile`,
   `test` and `build` scripts.
6. Create the baselines once, from `backend/`: `uv run kibo complexity --update-baseline`,
   `uv run kibo duplication --update-baseline` and `uv run kibo security --update-baseline`.
7. Run `make ci`, and call it from your CI or from a pre-push hook.

## License

[MIT](LICENSE).
