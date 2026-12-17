# RPS Board - Docker Image
# Build: docker build -t rps-board .
# Run:   docker run -d -p 8000:8000 -v rps-data:/app/static --name rps-board rps-board

FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=Asia/Shanghai

WORKDIR /app

# System deps for baostock/lxml
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libxml2-dev \
    libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

# Python deps
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# App code
COPY *.py .
COPY index.html .
COPY render.js .
COPY static/ ./static/
COPY tests/ ./tests/

# Ensure static dir exists for runtime JSON outputs
RUN mkdir -p /app/static/daily_cache /app/static/index_cache

# Non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Default: run web server (override with docker-compose command)
CMD ["python", "web_server.py"]