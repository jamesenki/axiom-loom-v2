# AXIOM-LOOM v2.0 Worker Dockerfile
# Temporal workflow worker

FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY apps/api/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY apps/worker ./apps/worker
COPY packages ./packages
COPY apps/api/app ./apps/api/app

# Set Python path
ENV PYTHONPATH=/app

# Run worker
CMD ["python", "-m", "apps.worker.main"]
