FROM --platform=linux/amd64 python:3.11-slim

WORKDIR /app

# Install python dependencies directly without apt network latency
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create non-root user and persistent data directory
RUN useradd -m -u 1000 appuser && \
    mkdir -p /data && \
    chown -R appuser:appuser /data /app

# Copy application source code
COPY backend/app ./backend/app
COPY backend/__init__.py ./backend/__init__.py

ENV DATABASE_PATH=/data/queueiq.db
ENV PYTHONUNBUFFERED=1

USER appuser

EXPOSE 8000

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
