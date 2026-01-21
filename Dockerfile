FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY input.py .
COPY input_backup.py .

# Create documents directory
RUN mkdir -p ./documents

# Set environment variables (these should be overridden at runtime)
ENV MASTER_KEY="default_key_change_me_in_production_32b"
ENV DB_NAME="app_vault.db"
ENV DB_USER="app_user"
ENV DB_PASS="change_me_in_production"
ENV SYNC_TOKEN="default_token_change_me"

# Run the application
CMD ["python", "input.py"]
