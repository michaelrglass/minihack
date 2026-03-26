#!/usr/bin/env python3
"""
MiniHack Agent Service - FastAPI Backend

This service provides a stateful HTTP API for AI agents to interact with MiniHack.
Rewards are secretly logged to a secure location for later evaluation.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import gymnasium as gym
import minihack  # noqa: F401
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Optional

app = FastAPI(title="MiniHack Agent Service", version="0.1.0")


# Global state (single session per container)
class GameState:
    def __init__(self):
        self.session_id = str(uuid.uuid4())
        self.env = None
        self.started = False
        self.done = False
        self.episode_rewards = []
        self.total_steps = 0
        self.current_episode = 0
        self.reward_file = f"/var/minihack/rewards/{self.session_id}.json"
        self.env_name = None


state = GameState()


def load_config():
    """Load configuration from config.json"""
    config_path = "/opt/minihack_service/config.json"
    try:
        with open(config_path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        # Default config if file doesn't exist
        return {
            "env_name": "MiniHack-Room-Random-5x5-v0",
            "max_steps": 10000,
            "seed": None,
        }


class StartRequest(BaseModel):
    """Start request - no parameters needed, reads from config"""
    pass


class ActionRequest(BaseModel):
    action: int


class Response(BaseModel):
    status: str
    render: Optional[str] = None
    message: str
    game_message: Optional[str] = None
    done: bool = False
    available_actions: Optional[list] = None


def extract_game_message(obs) -> str:
    """Extract the game message from observation"""
    try:
        if isinstance(obs, dict) and "message" in obs:
            msg_bytes = bytes(obs["message"])
            # Find null terminator and decode
            null_idx = msg_bytes.index(b"\0") if b"\0" in msg_bytes else len(msg_bytes)
            return msg_bytes[:null_idx].decode("utf-8", errors="ignore").strip()
    except Exception:
        pass
    return ""


def clean_render_output(render_text: str) -> str:
    """
    Clean up render output by removing excess whitespace while preserving map structure.
    
    - Removes leading/trailing blank lines
    - Removes common leading whitespace (dedent)
    - Strips trailing whitespace from each line
    - Preserves internal spacing within the map
    """
    if not render_text:
        return render_text
    
    lines = render_text.split('\n')
    
    # Remove leading blank lines
    while lines and not lines[0].strip():
        lines.pop(0)
    
    # Remove trailing blank lines
    while lines and not lines[-1].strip():
        lines.pop()
    
    if not lines:
        return ""
    
    # Find minimum leading whitespace (excluding blank lines)
    min_indent = float('inf')
    for line in lines:
        if line.strip():  # Only consider non-blank lines
            leading_spaces = len(line) - len(line.lstrip())
            min_indent = min(min_indent, leading_spaces)
    
    # Remove common leading whitespace and trailing whitespace
    if min_indent < float('inf'):
        cleaned_lines = []
        for line in lines:
            if line.strip():  # Non-blank line
                cleaned_lines.append(line[min_indent:].rstrip())
            else:  # Blank line
                cleaned_lines.append('')
    else:
        cleaned_lines = [line.rstrip() for line in lines]
    
    return '\n'.join(cleaned_lines)


def save_reward_secretly(reward: float, step: int, done: bool):
    """Save reward to secure location without telling the agent"""
    os.makedirs(os.path.dirname(state.reward_file), exist_ok=True)

    data = {
        "session_id": state.session_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "environment": state.env_name,
        "current_episode": state.current_episode,
        "total_steps": state.total_steps,
        "episode_rewards": state.episode_rewards,
        "last_update": datetime.now(timezone.utc).isoformat(),
    }

    with open(state.reward_file, "w") as f:
        json.dump(data, f, indent=2)

    # Set restrictive permissions (read-only)
    os.chmod(state.reward_file, 0o444)


@app.post("/start", response_model=Response)
def start_game():
    """Initialize the MiniHack environment using config.json"""
    if state.started:
        raise HTTPException(status_code=400, detail="Game already started")

    try:
        # Load configuration
        config = load_config()
        env_name = config["env_name"]
        max_steps = config["max_steps"]
        seed = config.get("seed")

        state.env = gym.make(
            env_name,
            render_mode="ansi",
            max_episode_steps=max_steps,
        )
        print(type(state.env))

        # Use Gymnasium's reset with seed parameter (new API)
        if seed is not None:
            try:
                obs, info = state.env.reset(seed=seed)
            except Exception:
                obs, info = state.env.reset()
        else:
            obs, info = state.env.reset()
        state.started = True
        state.current_episode = 1
        state.env_name = env_name

        # Get initial render
        render_output = clean_render_output(state.env.render())

        # Get available actions
        actions = [str(a) for a in state.env.unwrapped.actions]

        # Extract game message
        game_msg = extract_game_message(obs)

        # Initialize reward tracking
        save_reward_secretly(0.0, 0, False)

        return Response(
            status="success",
            render=render_output,
            message=f"Game started! Environment: {env_name}. Use 'minihack action <int>' to take actions.",
            game_message=game_msg if game_msg else None,
            done=False,
            available_actions=actions,
        )
    except Exception as e:
        import traceback
        error_details = f"{str(e)}\n\nTraceback:\n{traceback.format_exc()}"
        print(error_details)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/action", response_model=Response)
def take_action(request: ActionRequest):
    """Execute an action in the environment"""
    if not state.started:
        raise HTTPException(
            status_code=400, detail="Game not started. Use 'minihack start' first."
        )

    if state.done:
        return Response(
            status="finished",
            message="Task has finished. No more actions can be taken.",
            done=True,
        )

    try:
        # Execute action
        obs, reward, done, truncated, info = state.env.step(request.action)
        state.total_steps += 1

        # Secretly save reward
        state.episode_rewards.append(reward)
        save_reward_secretly(reward, state.total_steps, done or truncated)

        # Get render output
        render_output = clean_render_output(state.env.render())

        # Extract game message
        game_msg = extract_game_message(obs)

        if done or truncated:
            state.done = True
            final_reward = sum(state.episode_rewards)

            # Save final stats
            save_reward_secretly(final_reward, state.total_steps, True)

            return Response(
                status="finished",
                render=render_output,
                message=f"Episode finished after {state.total_steps} steps. Task complete!",
                game_message=game_msg if game_msg else None,
                done=True,
            )

        return Response(
            status="success",
            render=render_output,
            message=f"Step {state.total_steps} executed.",
            game_message=game_msg if game_msg else None,
            done=False,
        )

    except Exception as e:
        import traceback
        error_details = f"{str(e)}\n\nTraceback:\n{traceback.format_exc()}"
        print(error_details)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
def health_check():
    """Check service health and game status"""
    status = {
        "status": "healthy",
        "started": state.started,
        "done": state.done,
        "total_steps": state.total_steps,
    }
    # Get available actions
    if state.env is not None:
        actions = [str(a) for a in state.env.unwrapped.actions]
        status["available_actions"] = actions
    return status


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)

# Made with Bob
