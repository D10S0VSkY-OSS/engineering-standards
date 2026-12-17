# Call `make ci` from your CI or from a pre-push hook.
.PHONY: ci ci-backend ci-web
ci: ci-backend ci-web

ci-backend:
	cd backend && uv sync --locked && uv run kibo verify
	git diff --exit-code -- backend ':!backend/.secrets.baseline'

ci-web:
	cd web && bun install --frozen-lockfile && bunx steiger ./src --fail-on-warnings
	cd web && bun run lint && bun run compile && bun run test && bun run build
