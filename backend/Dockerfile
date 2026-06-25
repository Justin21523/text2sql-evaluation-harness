FROM python:3.11-slim

WORKDIR /app
COPY backend/pyproject.toml /app/backend/pyproject.toml
RUN pip install uv && cd /app/backend && uv sync
COPY backend /app/backend
COPY data/sample /app/sample-data
COPY configs /app/configs
WORKDIR /app/backend
EXPOSE 8000
CMD ["uv", "run", "uvicorn", "text2sql_harness.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
