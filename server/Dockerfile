FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PATH="/app/.venv/bin:$PATH"

# Install dependencies before copying the source, so this layer is rebuilt
# only when the lock file changes.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY migrations ./migrations
COPY src ./src
RUN uv sync --frozen --no-dev

RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
# Migrate and create the first Admin, then replace the shell with the server.
CMD ["sh", "-c", "alembic upgrade head && python -m logplatform.seed && exec gunicorn --bind 0.0.0.0:8000 --workers 2 --access-logfile - logplatform.wsgi:app"]
