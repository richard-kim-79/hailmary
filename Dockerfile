# Use Python 3.11 slim as base
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy project files
COPY . .

# Install hailmary and runtime deps
RUN pip install --no-cache-dir .

# Default: run the live demo
CMD ["python3", "demo_live.py"]
