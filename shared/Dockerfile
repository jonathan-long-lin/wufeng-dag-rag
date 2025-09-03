# Use Python 3.12 slim image as base
FROM python:3.12-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Set working directory
WORKDIR /app

# Copy uv configuration files and README
COPY pyproject.toml uv.lock README.md ./

# Copy the source code (needed for editable install)
COPY dagster_project/ ./dagster_project/

# Install dependencies using uv
RUN uv sync --frozen --no-cache

# Copy the rest of the application code
COPY . .

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash dagster
RUN chown -R dagster:dagster /app
USER dagster

# Expose Dagster webserver port
EXPOSE 3000

# Set the default command to run Dagster webserver
CMD ["uv", "run", "dagster", "dev", "--host", "0.0.0.0", "--port", "3000"]
