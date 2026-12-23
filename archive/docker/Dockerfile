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

# Create a non-root user (Hugging Face requires UID 1000)
RUN useradd -m -u 1000 user

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONPATH="/app/src"

# Copy application source and required artifacts
COPY src/ /app/src/
COPY app/ /app/app/
COPY scripts/ /app/scripts/
COPY models/ /app/models/
COPY reports/ /app/reports/
COPY configs/ /app/configs/

# Create necessary shared directories and set permissions
RUN mkdir -p /app/logs && \
    chown -R user:user /app

USER user

# Hugging Face Spaces exposes port 7860
EXPOSE 7860

# Add a basic healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:7860/api/v1/health || exit 1

# Provide a default entrypoint to start the API
CMD ["uvicorn", "telco_churn.api.main:app", "--host", "0.0.0.0", "--port", "7860"]
