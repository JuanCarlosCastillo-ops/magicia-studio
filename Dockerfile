FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml ./
COPY app ./app
COPY frontend ./frontend
COPY docs ./docs
COPY scripts ./scripts
RUN pip install --no-cache-dir -e .
ENV DATABASE_PATH=/app/data/edupilot.sqlite3
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
