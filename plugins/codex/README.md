# LLM Games

Small, silly games you play by chatting with an AI: an interrogation, an emoji duel, a mind reader and a stubborn used car seller. You can play in any language the AI speaks.

## Install

In Claude, open the Plugins page, add the marketplace `IdanGib/LLM-games`, then add `llm-games` from it. In Claude Code:

```
/plugin install llm-games --marketplace IdanGib/LLM-games
```

## Play

Type `/llm-games:games` in Claude or `$llm-games:games` in Codex to see the list and pick one, or start a game by its name, such as `/llm-games:alibi`. While a game runs, everything you write is part of it. To step out, use `/llm-games:pause`, `continue`, `reset`, `stop` or `exit`, or write only the word. To make a game of your own, start `create-game` and describe your idea.

On a computer, the games also play their own music and effects. They start by themselves, and you can say "quieter" or "no sound" at any time.

## Data

The games are instructions for the AI and send nothing anywhere. The sound is a small program that runs on your computer, plays the files in this folder, remembers the volume and uses no network.

This folder is made by `tools/build.py` in https://github.com/IdanGib/LLM-games. Change the games there.
