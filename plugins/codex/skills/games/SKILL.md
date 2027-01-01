---
name: games
description: Shows the menu of installed chat games and starts the one the player picks. Use when the player types /games, says only "games" after a game, asks which games are available or how the games work, or says they are bored or want to play something without naming a game.
---

# Games menu

Show this list and the two lines under it, translated into the player's language. Keep the commands as they are, but in the ChatGPT app start them with `@`.

<!-- GAMES:START (written by tools/build.py) -->
1. **Alibi** `$llm-games:alibi`: You are the suspect. Survive 8 questions without contradicting yourself.
2. **Emoji Duel** `$llm-games:emoji`: Guess the movie from the emojis, then send your own and try to stump the AI.
3. **Mind Reader** `$llm-games:mindreader`: Think of anything. The AI has 20 yes-or-no questions to guess it.
4. **Used Car** `$llm-games:used-car`: Talk the seller down to half the price. He has an answer for everything.
<!-- GAMES:END -->

- **In a game:** `$llm-games:pause`, `continue`, `reset`, `stop`, `exit`. You can also write only the word. For the sound, write `quieter`, `louder` or `no sound`.
- **Make your own:** `$llm-games:create-game`

Then ask which one they want. Add nothing else: no rules and no tips.

When the player picks a game by name, number or command, open that game's skill and start playing at once. If they say "surprise me", choose one yourself. If that skill is not available, tell them it isn't installed.
