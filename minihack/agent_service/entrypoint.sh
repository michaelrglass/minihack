#!/bin/bash
set -e

# Create log directory
mkdir -p /var/log/minihack

# Start uvicorn in the background with logging
uvicorn server:app --host 127.0.0.1 --port 8000 --app-dir /opt/minihack_service \
    > /var/log/minihack/service.log 2>&1 &
UVICORN_PID=$!

# Wait a moment for service to start
sleep 2

# Print startup message
echo "MiniHack service started. Use 'minihack start' to begin."
# echo "Service logs: /var/log/minihack/service.log"

# Function to handle shutdown
shutdown() {
    echo "Shutting down MiniHack service..."
    kill -TERM "$UVICORN_PID" 2>/dev/null || true
    wait "$UVICORN_PID"
    exit 0
}

# Trap signals for graceful shutdown
trap shutdown SIGTERM SIGINT EXIT

# If arguments provided, execute them (e.g., bash)
if [ $# -gt 0 ]; then
    exec "$@"
else
    # Otherwise wait for uvicorn process
    wait "$UVICORN_PID"
fi

# Made with Bob
