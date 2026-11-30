FROM python:3.11-slim-bullseye

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install python dependencies directly without slow OS package manager
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create non-root user and persistent data directory
RUN useradd -m -u 1000 appuser && \
    mkdir -p /data && \
    chown -R 1000:1000 /data /app

# Copy application source code
COPY backend/app ./backend/app
COPY backend/__init__.py ./backend/__init__.py

ENV DATABASE_PATH=/data/queueiq.db

USER 1000:1000

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
