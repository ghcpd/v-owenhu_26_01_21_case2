# Dockerfile for Secure Document Manager
# Multi-stage build for security

FROM python:3.11-slim as base

# Security: Run as non-root user
RUN groupadd -r appgroup && useradd -r -g appgroup appuser

# Set working directory
WORKDIR /app

# Copy requirements first for layer caching
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY input.py .
COPY input_backup.py .
COPY auto_test.py .
COPY run_test.sh .

# Create necessary directories
RUN mkdir -p /app/documents /app/logs && \
    chown -R appuser:appgroup /app

# Set environment variables (override in production)
ENV MASTER_KEY="your-32-character-secret-key!!"
ENV SYNC_TOKEN="your-sync-token-here"
ENV DB_NAME="app_vault.db"
ENV DB_USER="app_user"
ENV DB_PASS="secure_password"

# Switch to non-root user
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=3s \
    CMD python -c "import input; print('OK')" || exit 1

# Default command
CMD ["python", "input.py"]
