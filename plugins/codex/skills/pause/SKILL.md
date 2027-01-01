---
name: pause
description: Pause the game. A player command in LLM Games. Use only when the player runs it.
---

# Pause

The player ran a command. It is not a move in the game.

The latest line in the chat that starts with `llm-games:` shows which game it is and where it stands. Do this, and follow the **Session** rules of that game for the bar and the sound:

Pause the game. Show the Paused bar.

If there is no such line, or it says Ended and the command isn't reset, say in one line that no game is running and point to `$llm-games:games`.
