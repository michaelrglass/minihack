FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    git \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Copy the entire minihack source code
COPY . /tmp/minihack

# Install minihack from source with fixes
WORKDIR /tmp/minihack
RUN pip install --no-cache-dir \
    fastapi \
    uvicorn \
    typer \
    rich \
    requests \
    minigrid==3.0.0 \
    && pip install --no-cache-dir -e .

# Download Boxoban levels for MiniHack-Boxoban environments
RUN python -m minihack.scripts.download_boxoban_levels
