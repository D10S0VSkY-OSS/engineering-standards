# AGENTS.md: engineering standards

Rules for people and coding agents, in any project and language. They are mandatory for all
new code and for any code you touch.

**How they apply**
- Sections 0, 1, 2 and 5 to 11 apply to every language. Section 3 applies to Python services
  and section 4 to web frontends. Skip what the project does not have.
- The project's own `AGENTS.md` or `CLAUDE.md` wins where the two conflict.
- In an existing project, keep its language, framework, tools and layout. Do not restructure
  it or add tools unless asked.
- Match the size of the solution to the problem. A script, a library or a prototype does not
  need contexts, layers, events or ADRs.

## 0. Before writing code

1. Read the spec for the work, if there is one. If the work is not trivial and has none,
   write a short one first: proposal, design and tasks. Use the project's tool, or
   [OpenSpec](https://github.com/Fission-AI/OpenSpec) if it has none.
2. Check whether it already exists: in the repository, the standard library, the framework or
   an installed dependency, in that order.
3. State which context (backend) or slice (frontend) the change belongs to. If it fits none,
   ask before creating one.

**Never do this to make a check pass:** add exceptions or baseline entries, disable rules,
silence a linter inline (`noqa`, `biome-ignore`, `#[allow]`), lower the coverage threshold, or
use `--no-verify`. If a rule blocks the work, stop and explain the conflict. Only a person can
approve an exception, with the reason written in the PR.

## 1. Architecture

For applications with business logic, the default is a modular monolith with pragmatic DDD and
hexagonal architecture.

- **Not by default:** microservices, event sourcing or full CQRS. Proposing one requires a
  measured problem and an approved ADR.
- **SOLID and YAGNI.** No singletons, tight coupling, untestable code, premature
  optimization, cryptic names or duplication.
- **Business language** in code, API and screens. Keep a short glossary next to the design.

## 2. Backend, in any language

```
src/<app>/
  <context>/           # business name: billing, identity; never services or models
    domain/            # entities, value objects, rules and ports (interfaces)
    application/       # use cases and every DTO
    infrastructure/    # HTTP routes, repositories, external clients and tasks
  shared_kernel/       # the minimum that several contexts share
  composition/         # builds the app and connects ports to adapters
```

- Dependencies point inward: `infrastructure → application → domain`.
- `domain` and `application` do not import web frameworks, ORMs, queues, HTTP clients or cloud
  SDKs.
- A context never imports another one or reads its tables. They communicate through a port
  connected in `composition`, or through an event.
- `shared_kernel` imports no context.
- Every data source (database, S3, external API) sits behind a port and a repository.
- An ORM model is never an API schema. Routes only translate HTTP into a use case.
- Limits, unless the project sets its own: 300 lines per file, 50 per function, 100 characters
  per line, complexity 10.
- Use the language's own boundaries where they exist, such as crates in Rust, or packages and
  `internal/` in Go.

## 3. Python services: `kibo_fwk`

[`kibo_fwk`](https://github.com/D10S0VSkY-OSS/kibo_fwk) is an open source (MIT) framework on
FastAPI, with security closed by default and the `kibo` quality CLI.

- **New Python services use it**: `uv add "kibo-fwk[uvicorn,resilience]>=0.2.1,<0.3"`.
  Documentation: https://docs.kibo-fwk.kiboup.com
- **If the project already depends on it**, the table below is mandatory.
- **If the project uses another framework**, keep it and apply the same principles with its
  own tools.

| To | Use | Do not use |
|---|---|---|
| Create the service | `kibo_fwk.http.service.create_service_app` | `FastAPI()` |
| Read configuration | `kibo_fwk.settings.KiboSettings` | `os.environ`, `os.getenv`, `BaseSettings` |
| Protect a route | `Security(current_principal, scopes=[...])` from `kibo_fwk.security` | a custom `Depends` |
| Declare public routes | `PublicSurface`, with `assert_public_surface` in a test | ad hoc exceptions |
| Call an external API | `kibo_fwk.resilience.ResilientAsyncClient` | `requests`, bare httpx |
| Retry another operation | `kibo_fwk.resilience.resilient_call` | `tenacity` or custom loops |
| Expose agents | `kibo_fwk.a2a`, `kibo_fwk.mcp`, `kibo_fwk.agui` | custom protocols |
| Run quality checks | `uv run kibo verify` | custom scripts |

- `kibo_fwk` has no circuit breaker or outbox yet. Keep your own behind a port, or propose
  adding it to the framework.

## 4. Web frontend

Three ideas work together, each with its own job:

- **Vertical slicing:** code is grouped by business area, not by file type.
- **[Feature-Sliced Design](https://feature-sliced.design/blog/ddd-for-frontend-devs):**
  defines the layers and who can import whom.
- **Atomic Design:** organizes visual components only, in `shared/ui` and the design system.

```
app/                   # Next.js App Router: routes only: they re-export from src/_pages
src/
  _app/                # providers, global styles and start-up
  _pages/<page>/       # composes one screen
  widgets/<block>/     # large block that combines several features
  features/<action>/   # something a person does: pay-invoice
  entities/<concept>/  # business concept: invoice
  shared/              # ui, api, lib and config, with no business knowledge
```

- A layer imports only from the layers below it. `_app` and `_pages` start with an underscore
  to avoid clashing with Next.js.
- Two slices in the same layer never import each other. Combine them in a higher layer. Only
  `entities` may use `@x`, as an exception.
- Split each slice into `ui`, `model`, `api` and `lib`, only as needed.
- Each slice exposes an `index.ts` with named exports, never `export *`. Outside code imports
  only that file; server-only code goes in `index.server.ts`.
- DDD mapping: concepts and their rules go in `entities`, actions in `features`, and API
  adapters in the `api` segment.
- **Atomic Design:** atoms and molecules with no business knowledge go in `shared/ui`. A
  component that knows the business goes in `entities`, `features` or `widgets`.
- **Design system first:** use the project's components before writing new ones, and import
  only the entry points you need.
- **Server first**, when the framework supports it: server components by default, and
  `"use client"` only in interactive leaves. Server Actions validate their input with a schema
  and check permissions.
- **BFF:** access and refresh tokens never reach the browser. Use an opaque `HttpOnly` cookie.
- Without Next.js (Vite), use the same layers, with `app` and `pages` without the underscore.

## 5. Data, events and failures

- **Tenant isolation**, in multi-tenant products: every table with customer data carries the
  tenant identifier and a row-level security policy, if the database supports it. The app connects with a role that cannot bypass it. A test proves
  that one tenant cannot see another tenant's data.
- **Events:** when another context must learn about a change, store the event in the outbox
  table within the same transaction. A task publishes it afterwards.
- **Idempotency:** consumers, webhooks and tasks tolerate receiving the same thing twice.
- **External calls:** always set a timeout. Retry only when repeating the operation is safe.
  Add a circuit breaker when a provider outage can block the user.
- **Migrations:** add first, then migrate the data, and remove last, in separate deployments.

## 6. Security

- Everything is closed by default. If a permission check fails to run, deny access.
- No secrets in git, logs or images.
- Validate all external input at the boundary.
- A new HIGH or CRITICAL finding blocks the merge.

## 7. Observability

- Every service exposes health and readiness probes, and emits traces, metrics and logs without
  personal data.
- Every critical flow has a service level objective and an alert that reaches a person.
- Every background process (queues, synchronization, replicas) measures its lag and alerts
  when it stops.

## 8. Decisions (ADR)

Each architecture decision takes one page in `docs/adr/NNNN-title.md`: context, decision,
alternatives and consequences. An accepted ADR is never rewritten; a new one replaces it.

## 9. What enforces each rule

| Rule | Python | TypeScript | Other languages |
|---|---|---|---|
| Layers and contexts | `import-linter` | Steiger | ArchUnit (Java), `depguard` (Go), crates (Rust) |
| No context without rules, no new exceptions | `test_architecture.py` | none yet | a similar test |
| Framework usage | ruff `TID251` | `no-restricted-imports` | the project's linter |
| Size, complexity, duplication, security | `kibo verify` | the project's linter | the project's linter |

RLS, idempotency, outbox, alerts and ADRs need dedicated tests and PR review.

One command runs every automatic check, the same locally and in CI: `make ci`, unless the
project has another. A change is done when:

- [ ] That command passes with no new exceptions.
- [ ] New logic has tests, and it has been tried in the real app.
- [ ] The tasks in the spec are ticked, and any architecture decision has an ADR.
- [ ] The summary says what was not checked.

## 10. Legacy code

- New code complies from day one, even inside an old repository.
- Debt is recorded with a date and **can only go down**.
- When you touch a file that has debt, do not make it worse. Never mix a large refactor with
  a new feature: open one PR for each.

## 11. Git

- Conventional Commits, unless the project uses another convention, and small PRs. Run `git add` with explicit paths.
- Commit, push or publish only when asked.
- Use the package manager of the project's lock file. In new projects: `uv` for Python and
  `bun` for JavaScript.
