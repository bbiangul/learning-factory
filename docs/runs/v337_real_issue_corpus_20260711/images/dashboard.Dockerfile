FROM python:3.13-slim

RUN python -m pip install --no-cache-dir "uv>=0.8,<1"
WORKDIR /deps
COPY api/pyproject.toml api/uv.lock ./
RUN uv sync --frozen --no-install-project --group dev

ENV PATH="/deps/.venv/bin:${PATH}"
