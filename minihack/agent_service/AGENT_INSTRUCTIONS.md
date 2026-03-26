# MiniHack Challenge

Your task is to play MiniHack and achieve the highest reward possible.

## Available Commands

### Start the game
```bash
minihack start
```
This initializes the environment and shows you the initial state.
**Can only be called once per session.**

The environment is pre-configured and cannot be changed.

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

# The game will show you available actions with their IDs
# Take some actions based on what you see
minihack action 0
minihack action 5
minihack action 12

# Continue playing until the game tells you it's finished
```

## Understanding the Game

- **Actions**: Each action is represented by an integer ID (0, 1, 2, etc.)
- **State**: After each action, you'll see the current game state rendered as text
- **Goal**: Navigate the environment, complete tasks, and maximize your score
- **Completion**: The game will tell you when the episode is finished

## Strategy Tips

1. **Start by exploring**: Use movement actions to understand the environment
2. **Read the state carefully**: The rendered output shows your position, items, and obstacles
3. **Try different actions**: Experiment to learn what each action does
4. **Be systematic**: Keep track of what works and what doesn't
5. **Adapt your strategy**: Learn from each step to improve your approach

## Common Action Types

While specific action IDs vary by environment, common actions include:
- Movement (north, south, east, west, etc.)
- Interaction (pick up items, open doors, etc.)
- Combat (attack, defend, etc.)
- Special abilities (search, apply, etc.)

## Notes

- Actions are integers corresponding to game commands
- The game will tell you when it's finished
- Try to maximize your score!
- You can check the status at any time with `minihack status`
- Once the game is finished, no more actions can be taken

## Getting Started

Run `minihack start` to begin your challenge!