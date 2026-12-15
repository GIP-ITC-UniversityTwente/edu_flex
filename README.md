# EduFlex (Flexible Education)

EduFlex turns a learner's own description of where they are and where they want to go into a learning path: an ordered list of courses from the catalogue that teaches the skills they are missing.

A learner writes something like *"I am a hydrologist and want to learn remote sensing with Python for flood mapping"*. EduFlex reads the current and target skills from that text, finds matching courses, checks prerequisites, and returns a path that the learner can save, correct with follow-up messages, and track as they finish courses.

## How it works

The language model is used only to understand text. Course selection and ordering is deterministic code, so the same profile always gives the same path.

1. **Extract a profile.** An LLM turns the free text into a structured profile (current skills, target role, target skills). The output is validated against a schema; an invalid reply is retried up to twice with the validation error.
2. **Normalise skills.** Near-duplicate skills are merged using sentence embeddings (`all-MiniLM-L6-v2`).
3. **Search courses.** Courses are ordered by vector similarity to the target skills (PostgreSQL with pgvector).
4. **Build the path.** A greedy builder adds courses whose prerequisites are met and that teach a still-missing target skill, until the target is covered or no course helps.

Logged-in learners get a conversation history: a follow-up such as *"I already know Python"* is checked by the model (is it a change, unrelated, or an injection attempt?) before the path is rebuilt.

The same steps are exposed as tools (`extract_profile`, `search_courses`, `check_prerequisites`, `build_path`) and through an optional local MCP server, so the evaluation suite and the API run the same code.

## Tech stack

| Part | Technology |
|---|---|
| Frontend | Angular 20 (standalone components), Tailwind CSS, Angular Material |
| Backend | Python 3.12, Flask, SQLAlchemy, Alembic (Flask-Migrate), Gunicorn |
| Database | PostgreSQL with the `vector` (pgvector) extension |
| Models | A hosted OpenAI-compatible LLM (default) or a local Ollama model; sentence-transformers for embeddings (CPU) |
| Auth | Email and password, or OAuth with Google, GitHub and LinkedIn; JWT in cookies |
| Deployment | Docker Compose with an nginx gateway; Redis for rate-limit counters |

## Repository layout

```
backend/            Flask API
  app.py            entry point (development server on port 5001)
  src/api/          routes: /v1 (app) and /auth
  src/agent/        LLM client, prompts, schemas, path tools
  src/models/       SQLAlchemy models
  migrations/       Alembic migrations
  scripts/          admin and data scripts (embeddings, admin role, MCP server)
  eval/             evaluation suite, test cases and saved results
  tests/            unit tests
frontend/           Angular app
nginx/              gateway config for the Docker stack
docker-compose.yml  full stack: api, redis, frontend, nginx
```

## Run with Docker

Requirements: Docker with Compose, and a PostgreSQL database the containers can reach (with the `vector` extension created by a superuser: `CREATE EXTENSION vector;`).

```bash
cp backend/.env.example .env    # then fill in the values (see Configuration)
docker compose up -d --build
```

The app is then at `http://127.0.0.1:8000` (set `HTTP_PORT` in `.env` to change the port). The gateway sends `/api/...` to the backend, with the `/api` prefix removed, and everything else to the frontend. The backend takes about a minute to become healthy while it loads the embedding model.

The code is built into the images, so rebuild after a change: `docker compose up -d --build api` (or `frontend`). The frontend's API address is set at build time with the `API_BASE` build argument (default `/api`).

## Run for development

**Backend** (from `backend/`):

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then fill in the values
flask db upgrade                   # apply the database migrations
python -m scripts.embed_courses --apply   # fill course embeddings (dry run without --apply)
python app.py                      # http://127.0.0.1:5001
```

**Frontend** (from `frontend/`):

```bash
npm install
npm start                          # http://localhost:4200
```

The development server forwards `/api/...` to the backend on port 5001, with the prefix removed, the same way the Docker gateway does.

To let a user manage the course catalogue, give them the admin role: `python -m scripts.set_admin grant <email>` (from `backend/`).

## Configuration

All backend settings are environment variables; `backend/.env.example` lists every one with its default. Never commit a filled-in `.env`.

| Setting | Purpose |
|---|---|
| `SECRET_KEY`, `JWT_SECRET_KEY` | Required. Long random values, e.g. `python -c "import secrets; print(secrets.token_hex(32))"`. The app refuses to start without them. |
| `DATABASE_URL` | PostgreSQL connection string |
| `LLM_PROVIDER` | `hosted` (default) or `ollama` |
| `HF_URL`, `HF_TOKEN` | Hosted model endpoint and token |
| `LLM_HOST`, `LLM_PORT` | Ollama address, when `LLM_PROVIDER=ollama` |
| `BACKEND_BASE_URL`, `FRONTEND_URL` | Public addresses, used for OAuth redirects. Behind the gateway, `BACKEND_BASE_URL` must end in `/api`. |
| `GOOGLE_*`, `GITHUB_*`, `LINKEDIN_*` | OAuth client ids and secrets |
| `COOKIE_SECURE`, `COOKIE_SAMESITE` | Cookie settings; set `COOKIE_SECURE=true` when served over HTTPS |
| `RATELIMIT_STORAGE_URI` | Rate-limit storage (`memory://` by default; Redis in Docker) |
| `TRACING_EXPORTER`, `REQUEST_METRICS` | OpenTelemetry tracing and the per-request metrics behind the admin monitoring page |

The hosted model at the University of Twente is reachable only from the campus network or over the university VPN.

## Tests and evaluation

```bash
# backend (from backend/)
pip install -r requirements-dev.txt
python -m unittest discover -s tests
ruff check .

# frontend (from frontend/)
npm test
```

Changes to prompts, models, retrieval or path building are measured before they are merged. The suite in `backend/eval/` holds synthetic learner descriptions with reviewed labels: a main set, plus sets for long input, prompt injection, follow-up turns and out-of-catalogue requests. It scores hit rate, path precision, coverage and constraint violations against a baseline run:

```bash
python -m eval.run_eval        # run the suite against the configured model
python -m eval.compare         # compare two runs
python -m eval.regression      # pass or fail against the baseline
```

Because the model is not fully deterministic, runs repeat each case and compare with bootstrap confidence intervals.

## Continuous integration

GitHub Actions (`.github/workflows/backend.yml`) runs on every pull request that touches `backend/`: ruff, the unit tests, and a replay that rebuilds every path of the baseline run from its saved profiles and fails if any path changes. CI does not call the model or a database.

## License

Apache License 2.0; see [LICENSE](LICENSE).
