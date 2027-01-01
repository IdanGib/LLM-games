---
name: llm-games
description: Plays short chat games with the player, such as {titles}. Use when the player asks which games there are, wants to play something, says they are bored, names one of these games, or wants to create a game of their own.
---

# LLM Games

Work in the player's language throughout.

If the player already named a game, start that one. Otherwise show this list and the two lines under it, translated, and ask which one they want. Add no rules and no tips.

{menu}
- **In a game:** write `pause`, `continue`, `reset`, `stop` or `exit`.
- **Make your own:** `@llm-games create-game`

When the player picks a game by name or number, read its file completely, then start playing at once. If they say "surprise me", choose one yourself.

{files}
Follow the file for the whole game, not just the first turn. When the player says "games", show the list again. When they start this skill with one of the words above, it is a command for the running game: do what that game's Session rules say.

If they want to make a game of their own, read `create-game.md` and follow it.
