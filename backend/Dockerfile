# --- Stage 1: Build dependencies ---
FROM python:3.12-slim AS builder

WORKDIR /app

# Install system dependencies required for building certain Python packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies into a local directory.
# CPU-only torch first, from PyTorch's CPU wheel index, with the same range as
# requirements.txt: the server has no GPU, and torch from PyPI is the CUDA build
# on Linux (15 nvidia packages). pip then keeps it when sentence-transformers
# asks for torch. CI installs torch the same way.
COPY requirements.txt .
RUN pip install --no-cache-dir --user "torch>=2.13,<2.16" --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir --user -r requirements.txt


# --- Stage 2: Final lightweight runtime ---
FROM python:3.12-slim AS runner

WORKDIR /app

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV FLASK_ENV=production

# Create a secure non-root user and group
RUN groupadd -g 10001 appgroup && \
    useradd -u 10001 -g appgroup -m -s /bin/bash appuser

# Copy installed dependencies from the builder stage
COPY --from=builder /root/.local /home/appuser/.local
COPY --from=builder /app/requirements.txt .

# Copy application source code and set ownership to the non-root user
COPY --chown=appuser:appgroup . .

# Ensure the non-root user's local bin is in the PATH
ENV PATH=/home/appuser/.local/bin:$PATH

# Switch to the non-root user
USER appuser

# Expose the production port
EXPOSE 5001

# Two PyTorch/OpenMP threads per process: 4 workers x 2 = 8 CPUs. With the
# default (4 per process) concurrent requests in different workers fight over
# the cores: measured 2026-12-11 in this container, 4 path builds at once took
# 7.7-10.3 s each, with 2 threads 1.1 s (alone 0.5 vs 0.6 s). Match it to the
# worker count and CPUs if either changes.
ENV OMP_NUM_THREADS=2

# Run the application using Gunicorn.
# --preload builds the app (and loads the embedding model) once in the master
# process; the 4 workers are forked from it and share the model weights instead
# of loading 4 copies (F12). Nothing may run model inference or open a database
# connection at startup, because those would then be shared across the fork.
# gunicorn.conf.py (read from /app) warms each worker's course encoding cache
# after the fork instead.
CMD ["gunicorn", "--bind", "0.0.0.0:5001", "--workers", "4", "--threads", "2", "--preload", "app:app"]
