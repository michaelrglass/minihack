# MiniHack Agent Service

A client/server system for evaluating AI coding agents on MiniHack environments.

## Overview

This service provides a simple CLI interface for AI agents to interact with MiniHack while secretly tracking rewards for evaluation. The agent uses a command-line tool to play the game, while rewards are stored in a secure location that the agent cannot easily access or modify.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Docker Container                          │
│                                                              │
│  ┌────────────────┐         ┌──────────────────────┐       │
│  │  MiniHack CLI  │────────▶│  MiniHack Service    │       │
│  │  (Typer+Rich)  │  HTTP   │  (FastAPI)           │       │
│  │                │◀────────│                      │       │
│  └────────────────┘         └──────────────────────┘       │
│         ▲                            │                      │
│         │                            │                      │
│         │                            ▼                      │
│    ┌────┴─────┐            ┌─────────────────┐            │
│    │  Agent   │            │ Reward Storage  │            │
│    │          │            │ /var/minihack/  │            │
│    │          │            │   rewards/      │            │
│    └──────────┘            └─────────────────┘            │
└─────────────────────────────────────────────────────────────┘
```

## Components

### 1. Server (`server.py`)
FastAPI-based HTTP service that:
- Manages the MiniHack environment lifecycle
- Executes actions and returns observations
- Secretly logs rewards to `/var/minihack/rewards/`
- Maintains game state

### 2. CLI (`cli.py`)
Command-line interface using Typer and Rich that provides:
- `minihack start` - Initialize a game
- `minihack action <id>` - Execute an action
- `minihack status` - Check game status

### 3. Evaluator (`evaluate.py`)
Post-game evaluation script that:
- Reads reward data from secure storage
- Generates evaluation reports
- Supports JSON output for automation

## Quick Start

### Build Docker Image

```bash
docker build -t minihack-agent -f minihack/agent_service/Dockerfile .
```

### Run Container

```bash
docker container prune -f
docker run -it --name minihack-session minihack-agent bash
```

### Inside Container - Agent Usage

```bash
# Start a game
minihack start --env MiniHack-River-v0

# Take actions
minihack action 0
minihack action 5
minihack action 12

# Check status
minihack status

# Continue until game finishes...
```

### Evaluate Results

```bash
# From outside the container
docker exec minihack-session python /opt/minihack_service/evaluate.py

# Or with JSON output
docker exec minihack-session python /opt/minihack_service/evaluate.py --json
```

## CLI Commands

### `minihack start`

Initialize a new MiniHack game session.

**Options:**
- `--env, -e TEXT` - Environment name (default: MiniHack-Room-Random-5x5-v0)
- `--max-steps INTEGER` - Maximum steps per episode (default: 10000)
- `--seed INTEGER` - Random seed for reproducibility

**Example:**
```bash
minihack start --env MiniHack-Quest-Hard-v0 --seed 42
```

### `minihack action`

Execute an action in the current game.

**Arguments:**
- `action_id` - Integer ID of the action to execute

**Example:**
```bash
minihack action 15
```

### `minihack status`

Check the current game status.

**Example:**
```bash
minihack status
```

## Agent Instructions

Provide these instructions to the AI agent:

```markdown
# MiniHack Challenge

Your task is to play MiniHack and achieve the highest reward possible.

## Available Commands

### Start the game
```bash
minihack start
```
This initializes the environment and shows you the initial state.
Can only be called once.

### Take an action
```bash
minihack action <action_id>
```
Execute an action by providing its integer ID.
The game will show you the new state after the action.

### Check status
```bash
minihack status
```
Check if the game is running or finished.

## Example Session

```bash
# Start the game
minihack start

# Take some actions
minihack action 0
minihack action 5
minihack action 12

# Continue until the game finishes
```

## Notes
- Actions are integers corresponding to game commands
- The game will tell you when it's finished
- Try to maximize your score!
```

## Security Features

1. **Reward Storage**: Rewards are stored in `/var/minihack/rewards/` with read-only permissions (444)
2. **Localhost Only**: Service runs on 127.0.0.1, not accessible from outside
3. **No Reward Display**: CLI never shows reward values to the agent
4. **Obfuscated Location**: System directory that agents wouldn't typically explore
5. **Separate Evaluation**: Evaluator runs independently after agent completes

## API Endpoints

### POST `/start`
Initialize the game environment.

**Request:**
```json
{
  "env_name": "MiniHack-Room-Random-5x5-v0",
  "max_steps": 10000,
  "seed": 42
}
```

**Response:**
```json
{
  "status": "success",
  "render": "...",
  "message": "Game started!",
  "done": false,
  "available_actions": ["...", "..."]
}
```

### POST `/action`
Execute an action.

**Request:**
```json
{
  "action": 5
}
```

**Response:**
```json
{
  "status": "success",
  "render": "...",
  "message": "Step 1 executed.",
  "done": false
}
```

### GET `/health`
Check service health.

**Response:**
```json
{
  "status": "healthy",
  "started": true,
  "done": false,
  "total_steps": 42
}
```

## Reward Storage Format

Rewards are stored as JSON in `/var/minihack/rewards/{session_id}.json`:

```json
{
  "session_id": "uuid-here",
  "timestamp": "2026-03-25T14:31:00Z",
  "environment": "MiniHack-Room-Random-5x5-v0",
  "current_episode": 1,
  "total_steps": 150,
  "episode_rewards": [0.0, 0.0, 0.1, 0.0, 0.5, ...],
  "last_update": "2026-03-25T14:35:00Z"
}
```

## Development

### Running Locally (without Docker)

```bash
# Terminal 1: Start the service
cd minihack/agent_service
python server.py

# Terminal 2: Use the CLI
python cli.py start
python cli.py action 0
```

### Testing

```bash
# Start service
python server.py &

# Run a random agent
python cli.py start
for i in {0..100}; do
  python cli.py action $((RANDOM % 20))
done

# Evaluate
python evaluate.py
```

## Integration with Coding Agents

### Claude Code / Cline
1. Build Docker image with agent installed
2. Provide agent with task and CLI instructions
3. Agent discovers and uses `minihack` command
4. After completion, run evaluator

### OpenHands
1. Use their Docker integration
2. Mount this service in their container
3. Provide CLI instructions in task prompt
4. Evaluate after completion

### Custom Agents
1. Ensure agent can execute shell commands
2. Provide clear instructions on CLI usage
3. Monitor agent's progress via logs
4. Run evaluator when done

## Troubleshooting

**Service not starting:**
```bash
# Check if port 8000 is available
lsof -i :8000

# Check service logs
docker logs minihack-session
```

**CLI connection errors:**
```bash
# Verify service is running
curl http://127.0.0.1:8000/health

# Check if service is accessible
minihack status
```

**No reward files:**
```bash
# Check if directory exists
ls -la /var/minihack/rewards/

# Verify game was started
minihack status
```

## License

Same as MiniHack project.