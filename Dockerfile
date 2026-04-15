FROM python:3.12-slim

# Metadata
LABEL maintainer="Ary HH (Caterya Technology) <cateryatechnology@proton.me>"
LABEL description="CATERYA Framework v2.0 — Physics-Inspired Ethical AI Evaluation"
LABEL version="2.0.0"

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY pyproject.toml ./
RUN pip install --no-cache-dir -e ".[ml,viz]" && \
    pip install --no-cache-dir uvicorn[standard]

# Copy source
COPY src/ ./src/
COPY examples/ ./examples/
COPY data/ ./data/

# Create non-root user
RUN useradd -m -u 1000 caterya && chown -R caterya:caterya /app
USER caterya

# Expose API port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s \
    CMD curl -f http://localhost:8000/v2/health || exit 1

# Default: run API server
CMD ["python", "-m", "uvicorn", "caterya.api:app", "--host", "0.0.0.0", "--port", "8000"]
