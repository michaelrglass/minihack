FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    git \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages
RUN pip install --no-cache-dir \
    minihack \
    fastapi \
    uvicorn \
    typer \
    rich \
    requests

# Download Boxoban levels for MiniHack-Boxoban environments
RUN python -m minihack.scripts.download_boxoban_levels

# Create secure reward directory
RUN mkdir -p /var/minihack/rewards && \
    chmod 755 /var/minihack/rewards

# Copy service files
COPY minihack/agent_service /opt/minihack_service

# Make CLI, scripts, and entrypoint executable
RUN chmod +x /opt/minihack_service/cli.py \
             /opt/minihack_service/evaluate.py \
             /opt/minihack_service/entrypoint.sh && \
    ln -s /opt/minihack_service/cli.py /usr/local/bin/minihack

# Create agent workspace
RUN mkdir -p /workspace
WORKDIR /workspace

# Expose port for service (optional, since we use localhost)
EXPOSE 8000

# Use ENTRYPOINT to always start service, CMD for default command
ENTRYPOINT ["/opt/minihack_service/entrypoint.sh"]
CMD ["/bin/bash"]