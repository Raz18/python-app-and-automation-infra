# python-app-and-automation-infra

A security log management platform, built as a learning project in two halves:
a production-style Flask server with a React UI, and a Python test automation
framework that exercises it from the outside.

| Folder | What it is |
| --- | --- |
| `server/` | Flask API: SQLAlchemy, Pydantic models, generated OpenAPI spec |
| `web/` | React + TypeScript + MUI single-page app |
| `automation/` | Black-box test framework: pytest, Playwright, httpx, xdist, Allure |
| `docs/adr/` | Architecture decisions and why they were made |
| `GLOSSARY.md` | The project's vocabulary |

## Run it

```sh
docker compose up -d --build --wait
```

- UI: http://localhost:8080
- API health check: http://localhost:8080/api/v1/health
- API docs: http://localhost:8080/openapi/
- First Admin: `admin` / `admin-password` (local stack only, set in `docker-compose.yml`)

## Run the automation suite

```sh
cd automation
uv sync
uv run playwright install chromium
uv run pytest -n auto
```
