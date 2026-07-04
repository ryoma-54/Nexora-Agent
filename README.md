# Atlas

Atlas is a modular AI agent platform. It is built as a modular monolith with
clean internal boundaries so that individual pieces (agent core, LLM
providers, memory, tools) can later be split out or scaled independently.

This is **Batch A**: the repository foundation and a runnable FastAPI
backend with health/version endpoints, configuration, logging, structured
error handling, and a consistent API response envelope. Everything else
(agents, tasks, memory, RAG, dashboard) is built in later batches on top of
this foundation.

## Project layout

```
atlas/
├── apps/
│   └── api/            FastAPI application (HTTP layer)
├── packages/
│   ├── agent_core/     Agent definitions, planning, execution loop (future)
│   ├── llm/            LLM provider abstraction (future)
│   ├── memory/         Memory system (future)
│   ├── tools/          Tool registry (future)
│   └── shared/         Cross-cutting utilities shared by all packages
├── tests/              Pytest test suite
└── docs/               Architecture and design docs
```

`apps/api` depends on `packages/*`. Packages must never import from `apps/*`,
which keeps the core agent logic reusable outside the HTTP layer (e.g. from
a CLI or a worker process later on).

## Requirements

- Python 3.12+
- pip

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate   # on Windows: .venv\Scripts\activate

cp .env.example .env

pip install -e ".[dev]"
```

## Run the API

```bash
uvicorn apps.api.main:app --reload
```

The API will be available at http://127.0.0.1:8000

- Interactive docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health
- Version info: http://127.0.0.1:8000/version

## Run tests

```bash
pytest
```

## Lint and type check

```bash
ruff check .
mypy .
```

## Configuration

All configuration is loaded from environment variables (see `.env.example`).
Copy `.env.example` to `.env` and adjust values as needed. Configuration is
parsed and validated with `pydantic-settings` in
`apps/api/core/config.py`.

| Variable          | Description                          | Default       |
|-------------------|---------------------------------------|---------------|
| `APP_NAME`        | Application name                     | `Atlas`       |
| `APP_ENV`         | Environment name                     | `development` |
| `APP_VERSION`     | Application version                  | `0.1.0`       |
| `APP_DEBUG`       | Enable debug mode                    | `true`        |
| `LOG_LEVEL`       | Logging level                        | `INFO`        |
| `API_HOST`        | Host to bind the API to              | `0.0.0.0`     |
| `API_PORT`        | Port to bind the API to              | `8000`        |
| `CORS_ORIGINS`    | Comma-separated allowed CORS origins | `*`           |

## API response shape

Every API response (success or error) follows the same envelope:

```json
{
  "success": true,
  "data": {},
  "error": null,
  "meta": {}
}
```

On failure:

```json
{
  "success": false,
  "data": null,
  "error": {
    "code": "NOT_FOUND",
    "message": "Resource not found",
    "details": {}
  },
  "meta": {}
}
```

## Uploading to GitHub

```bash
cd atlas
git init
git add .
git commit -m "Batch A: Atlas foundation"
git branch -M main
git remote add origin <your-empty-github-repo-url>
git push -u origin main
```

## Roadmap

- **Batch A (this batch):** repository foundation, FastAPI app, config,
  logging, error handling, health/version endpoints, tests.
- **Batch B (next):** database layer (PostgreSQL + SQLAlchemy + Alembic),
  users, organizations, auth.
- **Batch C:** projects/workspaces, agents (CRUD, roles, system
  instructions, settings).
- **Batch D:** LLM provider abstraction (`packages/llm`), tool registry
  (`packages/tools`).
- **Batch E:** agent planning + execution loop (`packages/agent_core`),
  task submission and results.
- **Batch F:** memory system (`packages/memory`), then knowledge base/RAG.
- **Batch G:** web dashboard (Next.js), deployment configuration (Docker,
  CI/CD).

See `docs/ARCHITECTURE.md` for more detail on the design decisions behind
this structure.
