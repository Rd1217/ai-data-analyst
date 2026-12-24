# ai-data-analyst

Natural-language analytics over a synthetic sales table. Optional LLM SQL generation, AST validation and read-only PostgreSQL execution.

## Quick start

Python 3.11+.

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Open http://localhost:8000/docs for the interactive API. POST /query {"question":"total sales by region"} after starting PostgreSQL with the provided Compose configuration.

Run tests with `python -m pytest -q`. Optional OpenAI credentials are supplied through environment variables, never committed.

## Architecture

Client → FastAPI → project-specific processing → JSON response.

## Scope

Portfolio prototype using synthetic data. No production performance claims. Authentication, deployment hardening and load testing are future work.

For the database demo run `docker compose up --build` instead of the local uvicorn command. The included passwords are local demo values only.
