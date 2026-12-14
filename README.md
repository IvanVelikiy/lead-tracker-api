# Lead Tracker API (FastAPI + SQLite)

A small REST API that stores classified sales leads in an SQL database. You can filter them, change their status and get statistics. It is the storage layer for the [AI Lead Classifier](https://github.com/IvanVelikiy/ai-lead-classifier): the classifier decides `hot`, `warm` or `cold`, this service keeps the leads.

## Endpoints

All endpoints except `/health` need the `X-API-Key` header.

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/leads` | Create a lead: `name`, `message`, `classification` |
| GET | `/leads` | List leads, filters `classification`, `status`, `limit` |
| GET | `/leads/{id}` | Get one lead |
| PATCH | `/leads/{id}` | Change status: `new`, `contacted`, `closed` |
| GET | `/stats` | Totals per classification (SQL `GROUP BY`) |

Interactive docs: `http://127.0.0.1:8000/docs`.

## Details

- plain SQL with parameterised queries (protects against SQL injection);
- request validation with Pydantic (`Literal` types give `422` for unknown values);
- `X-API-Key` authentication, compared in constant time;
- `404` for unknown leads, `401` for a missing or wrong key;
- database path configurable with the `DB_PATH` variable;
- tests run against a temporary database, so real data is never touched.

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r requirements.txt
```

Create a `.env` file with your own key:

```
API_KEY=your-long-random-key
```

Generate a key with `python -c "import secrets; print(secrets.token_urlsafe(32))"`, then start the server:

```bash
python -m uvicorn main:app --reload
```

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Structure

```
main.py              FastAPI app and endpoints
db.py                SQLite connection and schema
tests/               pytest tests
requirements.txt     dependencies
```

## What I learned

- Designing a small SQL table with a default value and querying it with `WHERE` and `GROUP BY`.
- Building a CRUD REST API with validation and correct status codes.
- Keeping secrets in `.env` and finding a bug (non-ASCII key) from a server traceback.
- Writing tests that use a temporary database.