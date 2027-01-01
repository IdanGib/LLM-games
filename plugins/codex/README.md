# LLM Games

Small, silly games you play by chatting with an AI: an interrogation, an emoji duel, a mind reader and a stubborn used car seller. You can play in any language the AI speaks.

## Install

In Claude, open the Plugins page, add the marketplace `IdanGib/LLM-games`, then add `llm-games` from it. In Claude Code:

```
/plugin install llm-games --marketplace IdanGib/LLM-games
```

## Play

Type `/llm-games:games` in Claude or `$llm-games:games` in Codex to see the list and pick one, or start a game by its name, such as `/llm-games:alibi`. While a game runs, everything you write is part of it. To step out, use `/llm-games:pause`, `continue`, `reset`, `stop` or `exit`, or write only the word. To make a game of your own, start `create-game` and describe your idea.

On a computer, the games also play their own music and effects. They start by themselves, and you can say "quieter" or "no sound" at any time. A small referee deals new cards every round and remembers your wins and best scores. Both need [Node.js](https://nodejs.org) on the computer. Without it the games play the same, only without sound and without a record.

## Data

The games are instructions for the AI and send nothing anywhere. Two small programs run on your computer: one plays the sound, the other deals the cards and keeps the record. They use no network. The volume is saved in `.llm-games.json` and the record in `.llm-games-records.json`, both in your home folder.

This folder is made by `tools/build.py` in https://github.com/IdanGib/LLM-games. Change the games there.
