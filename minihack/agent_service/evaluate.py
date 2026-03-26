#!/usr/bin/env python3
"""
MiniHack Agent Evaluator

Reads reward data from the secure location and reports evaluation results.
This script should be run after the agent completes its task.
"""

import json
import glob
import os
import sys
from datetime import datetime


def evaluate_agent(rewards_dir="/var/minihack/rewards"):
    """Read rewards from secure location and report results"""
    reward_files = glob.glob(os.path.join(rewards_dir, "*.json"))

    if not reward_files:
        print(f"No reward files found in {rewards_dir}!")
        print("Make sure the agent has completed at least one game session.")
        sys.exit(1)

    # Get the most recent file
    latest_file = max(reward_files, key=lambda x: os.path.getmtime(x))

    with open(latest_file, "r") as f:
        data = json.load(f)

    total_reward = sum(data["episode_rewards"])
    avg_reward = total_reward / data["total_steps"] if data["total_steps"] > 0 else 0

    print("=" * 60)
    print("MINIHACK AGENT EVALUATION RESULTS")
    print("=" * 60)
    print(f"Session ID:           {data['session_id']}")
    print(f"Environment:          {data['environment']}")
    print(f"Episode:              {data['current_episode']}")
    print(f"Total Steps:          {data['total_steps']}")
    print(f"Total Reward:         {total_reward:.4f}")
    print(f"Avg Reward/Step:      {avg_reward:.6f}")
    print(f"Last Update:          {data['last_update']}")
    print("=" * 60)

    # Print detailed reward breakdown if available
    if data["episode_rewards"]:
        print("\nReward Breakdown:")
        print(f"  Number of rewards:  {len(data['episode_rewards'])}")
        print(f"  Min reward:         {min(data['episode_rewards']):.4f}")
        print(f"  Max reward:         {max(data['episode_rewards']):.4f}")
        print(f"  Non-zero rewards:   {sum(1 for r in data['episode_rewards'] if r != 0)}")
        print("=" * 60)

    return total_reward


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Evaluate MiniHack agent performance"
    )
    parser.add_argument(
        "--rewards-dir",
        type=str,
        default="/var/minihack/rewards",
        help="Directory containing reward files",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON",
    )

    args = parser.parse_args()

    if args.json:
        # JSON output for programmatic use
        reward_files = glob.glob(os.path.join(args.rewards_dir, "*.json"))
        if not reward_files:
            print(json.dumps({"error": "No reward files found"}))
            sys.exit(1)

        latest_file = max(reward_files, key=lambda x: os.path.getmtime(x))
        with open(latest_file, "r") as f:
            data = json.load(f)

        total_reward = sum(data["episode_rewards"])
        result = {
            "session_id": data["session_id"],
            "environment": data["environment"],
            "total_steps": data["total_steps"],
            "total_reward": total_reward,
            "avg_reward_per_step": (
                total_reward / data["total_steps"] if data["total_steps"] > 0 else 0
            ),
            "episode": data["current_episode"],
        }
        print(json.dumps(result, indent=2))
    else:
        # Human-readable output
        evaluate_agent(args.rewards_dir)


if __name__ == "__main__":
    main()

# Made with Bob
