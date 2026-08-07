# ---------------------------------------------------
# Stage 1: Builder
# ---------------------------------------------------
FROM python:3.12-slim as builder

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Set up virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ---------------------------------------------------
# Stage 2: Final
# ---------------------------------------------------
FROM python:3.12-slim

# Create a non-root user
RUN groupadd -r appgroup && useradd -r -g appgroup appuser

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONPATH="/app/src"

# Copy application source
COPY src/ /app/src/
COPY app/ /app/app/
COPY scripts/ /app/scripts/

# Create necessary shared directories
RUN mkdir -p /app/models /app/reports /app/logs /app/configs && \
    chown -R appuser:appgroup /app

USER appuser

# By default, expose the API port
EXPOSE 8000
EXPOSE 8501

# Add a basic healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Provide a default entrypoint to start the API
CMD ["uvicorn", "telco_churn.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
