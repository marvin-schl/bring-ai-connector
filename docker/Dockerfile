# Multi-stage build for Bring! Connector
FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# Runtime stage
FROM python:3.11-slim

WORKDIR /app

# Create non-root user
RUN useradd -m -u 1000 bring && chown -R bring:bring /app

# Copy wheels from builder
COPY --from=builder /app/wheels /wheels
COPY --from=builder /app/requirements.txt .

# Install dependencies
RUN pip install --no-cache /wheels/*

# Copy application
COPY --chown=bring:bring src/ ./src/

# Create scripts directory and copy scripts
COPY --chown=bring:bring scripts/ ./scripts/
RUN chmod +x scripts/*.sh 2>/dev/null || true

# Switch to non-root user
USER bring

# Expose port for HTTP mode
EXPOSE 8000

# Health check for HTTP mode
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health').read()" || exit 1

# Entry point - mode selected via environment variable
ENTRYPOINT ["python", "-m", "src.main"]
