# Atlas Architecture

## Style: modular monolith

Atlas is built as a single deployable service (`apps/api`) backed by a set
of internal packages (`packages/*`) with clean boundaries. This gives most
of the benefit of a services architecture (separation of concerns,
independent testability, clear ownership of each subsystem) without the
operational overhead of running and coordinating multiple services before
there's a real reason to.

The dependency rule is one-directional:

```
apps/api  ──depends on──>  packages/*
packages/*  never import apps/*
```

This means the agent planning logic, LLM provider clients, memory system,
and tool registry are all usable from something other than the HTTP API —
a CLI, a background worker, a test harness — without any changes.

## Layers in `apps/api`

- **`api/`** — HTTP layer. Route modules define endpoints; `router.py`
  aggregates them. Route handlers should stay thin: parse input, call into
  `packages/*`, shape the response.
- **`core/`** — cross-cutting infrastructure: configuration (`config.py`),
  logging (`logging.py`), and error handling (`errors.py`). Nothing here is
  specific to any one feature.
- **`schemas/`** — Pydantic models shared across routes, most importantly
  the standard response envelope (`responses.py`).

## Response envelope

Every response, success or failure, has the same shape:

```json
{
  "success": true,
  "data": {},
  "error": null,
  "meta": {}
}
```

This is enforced in two places:

1. `apps/api/schemas/responses.py` defines `ok()` and `fail()` helpers that
   every route handler uses to build its response.
2. `apps/api/core/errors.py` registers exception handlers so that *any*
   exception — an explicit `AtlasError`, a FastAPI validation error, a
   plain HTTP exception, or an unhandled Python exception — is caught and
   converted into the same envelope shape before it reaches the client.
   Callers never see a raw traceback or a differently-shaped error body.

## Configuration

Configuration is centralized in `apps/api/core/config.py` using
`pydantic-settings`. `Settings` is loaded once per process (via
`functools.lru_cache` on `get_settings()`) from environment variables and
an optional `.env` file. No module should read `os.environ` directly;
everything goes through `get_settings()` so there is one validated source
of truth, and so tests can override configuration cleanly.

## Logging

Logging is structured (JSON lines) via `apps/api/core/logging.py`, so logs
can be shipped to any log aggregation system without custom parsing.
`configure_logging()` is called once at import time in `main.py` and is
idempotent, so it's also safe to import in tests.

## Error handling

Application code should raise `AtlasError` (or a subclass like
`NotFoundError`, `UnauthorizedError`, `ForbiddenError`,
`ValidationFailedError`) instead of returning ad hoc error dicts or
raising bare `HTTPException`s. Add new subclasses in `core/errors.py` as
new failure modes appear, each with its own `status_code` and stable
`code` string.

## Package scaffolding (future batches)

`packages/agent_core`, `packages/llm`, `packages/memory`, and
`packages/tools` currently contain only a module docstring describing
their eventual purpose. They are intentionally empty scaffolding — not
placeholders standing in for something that should already work — and
will be filled in as follows:

- **`packages/llm`** (Batch D) — a provider-agnostic interface for calling
  LLMs (chat completion, streaming, tool calling), with concrete adapters
  per provider.
- **`packages/tools`** (Batch D) — a registry that agents use to look up
  and invoke tools by name, with a consistent tool interface (name,
  description, input schema, handler).
- **`packages/agent_core`** (Batch E) — agent definitions (name, role,
  system instructions, assigned tools, settings) and the planning +
  execution loop that turns a submitted task into tool calls and a final
  result, using `packages/llm` and `packages/tools`.
- **`packages/memory`** (Batch F) — short-term and long-term memory for
  agents, followed by a knowledge base / RAG layer built on top of it.

`packages/shared` holds small cross-cutting utilities (id generation, time
helpers, common types) used by more than one package, to avoid
package-to-package dependencies for trivial things.

## Data layer (not yet present)

Batch A has no database. Batch B introduces PostgreSQL + SQLAlchemy +
Alembic, along with users, organizations, and auth, at which point a
`db/` or `packages/shared/db.py` module will hold the engine/session
setup and a `migrations/` directory (managed by Alembic) will track schema
changes.

## Testing

Tests live in `tests/`, mirroring the app structure as it grows. Batch A
includes tests for `/health`, `/version`, and the standard error envelope
using FastAPI's `TestClient`. As `packages/*` gain real logic, they should
get their own focused unit tests independent of the HTTP layer, since they
have no dependency on `apps/api` in the first place.
