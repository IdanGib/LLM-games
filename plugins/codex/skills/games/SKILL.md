---
name: games
description: Shows the menu of installed chat games and starts the one the player picks. Use when the player types /games, asks which games are available, or says they are bored or want to play something without naming a game.
---

# Games menu

Show this list, translated into the player's language. Write each command the way this app starts a skill: `/name` in Claude and Gemini, `@name` in ChatGPT, `$name` in Codex.

<!-- GAMES:START (written by tools/build.py) -->
1. **Alibi** `/alibi`: You are the suspect. Survive 8 questions without contradicting yourself.
2. **Emoji Duel** `/emoji`: Guess the movie from the emojis, then send your own and try to stump the AI.
3. **Mind Reader** `/mindreader`: Think of anything. The AI has 20 yes-or-no questions to guess it.
4. **Used Car** `/used-car`: Talk the seller down to half the price. He has an answer for everything.
<!-- GAMES:END -->

Then ask which one they want. Add nothing else: no rules and no tips.

When the player picks a game by name, number or command, open that game's skill and start playing at once. If they say "surprise me", choose one yourself. If that skill is not available, tell them it isn't installed.
