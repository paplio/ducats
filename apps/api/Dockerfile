FROM python:3.11-slim

WORKDIR /app
COPY apps/api/pyproject.toml /app/pyproject.toml
COPY apps/api/src /app/src
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir .
EXPOSE 8000
CMD ["uvicorn", "ducats.main:app", "--host", "0.0.0.0", "--port", "8000"]
