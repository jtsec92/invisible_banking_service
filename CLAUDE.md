# Claude Instructions

**Read `CLAUDE_CONTEXT.md` first** - it contains full project context and session history.

## TL;DR

This is a **complete** banking REST API with frontend for the FDE Tech Assessment.

- **Stack**: FastAPI + SQLite + JWT + Vanilla JS frontend
- **Tests**: 42 tests, all passing (`pytest -v`)
- **Run**: `uvicorn app.main:app --port 8000`
- **Access**: http://localhost:8000/ (frontend) | http://localhost:8000/api/docs (API)

## If Starting Fresh

```bash
pip install -r requirements.txt
cp .env.example .env
pytest -v  # verify tests pass
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Key Files

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI app + frontend serving |
| `app/routers/*.py` | API endpoints |
| `app/services/*.py` | Business logic |
| `frontend/` | Web UI (served at `/`) |
| `FDE_Tech_Assessment.pdf` | Original requirements |
