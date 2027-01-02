# LLM Games

Small, silly games you play by chatting with an AI. One install gives you every game.

**[See the games](https://idangib.github.io/LLM-games/)**

<!-- GAMES:START (written by tools/build.py) -->
| Game | Start it | What it is |
| --- | --- | --- |
| Alibi | `/llm-games:alibi` | You are the suspect. Survive 8 questions without contradicting yourself. |
| Emoji Duel | `/llm-games:emoji` | Guess the movie from the emojis, then send your own and try to stump the AI. |
| Mind Reader | `/llm-games:mindreader` | Think of anything. The AI has 20 yes-or-no questions to guess it. |
| Used Car | `/llm-games:used-car` | Talk the seller down to half the price. He has an answer for everything. |
<!-- GAMES:END -->

You can play in any language the AI speaks, Hebrew included.

## Install

Once per app. You get every game, and new games come with updates.

**Claude:** open [claude.ai/plugins](https://claude.ai/plugins), choose **Add**, **Add marketplace**, and enter `IdanGib/LLM-games`. Then find **llm-games** in the list and add it too. Type `/llm-games:games` in a new chat. ([full guide](docs/install-claude.md))

**Claude Code:** one line, then `/llm-games:games` in a new session.

```
/plugin install llm-games --marketplace IdanGib/LLM-games
```

**ChatGPT:** download [chatgpt-skill.zip](https://github.com/IdanGib/LLM-games/raw/main/downloads/chatgpt-skill.zip) and upload it under **Plugins**, **Skills**, **Add**. Then type `@llm-games` in a new chat. ([full guide, with the desktop app](docs/install-chatgpt.md))

**Codex:** two lines, then `$llm-games:games` in a new session.

```
codex plugin marketplace add IdanGib/LLM-games
codex plugin add llm-games@idangib
```

Gemini and others are planned.

To skip the menu, start a game by its name: `/llm-games:emoji` in Claude, `@llm-games emoji` in ChatGPT, `$llm-games:emoji` in Codex.

## While you play

Every message ends with the same bar:

> `llm-games:alibi | Question 3/8 | Strikes 1/3`
>
> `/llm-games: pause | reset | stop | exit`

While a game runs, everything you write is part of it. To step out, use a command:

| Command | What it does |
| --- | --- |
| `/llm-games:pause` | Pauses, so you can chat normally |
| `/llm-games:continue` | Goes on from the same point |
| `/llm-games:reset` | Starts a new round from zero |
| `/llm-games:stop` | Ends the round and shows the result so far |
| `/llm-games:exit` | Leaves at once, with no result |

Type `/llm-games` to see them in a list, or write only the word, such as `pause`. In Codex they start with `$` instead of `/`. In ChatGPT, write the word.

## Sound and fair play

On a computer, the games play their own music and effects in the Claude desktop app, Claude Code and Codex. It comes with the install and starts by itself. On the web and on phones the games play without it. [More about sound](docs/sound.md)

The sound and the referee need [Node.js](https://nodejs.org) on the computer. Without it the games play the same, only quietly and with cards the AI makes up.

A small referee comes along too. It deals a new crime, car or movie every round, and remembers your wins and best scores. [More about the referee](docs/referee.md)

## Add a game

**The easy way:** type `/llm-games:create-game` in Claude (`@llm-games` in ChatGPT, `$llm-games:create-game` in Codex) and describe your idea. The AI writes the game, tests it, plays it with you and helps you send it here. You don't need to know how to code.

**By hand:**

1. Create `skills/<game>/SKILL.md`. The folder name becomes the command. Write only the game: the bar, the commands and the rules for the tools come from `core/`. Copy `skills/mindreader/SKILL.md` as a starting point.
2. Fill in `name`, `description`, and `title`, `tagline`, `color` and `status` under `metadata`. The menu, the website and the bar are made from these. `pink` is the only color not used yet, and sharing a color is fine.
   For a character on the website, add a cut-out picture at `docs/site/<game>.webp`. Without one, the game gets the mascot.
3. Run `python3 tools/build.py`. It checks the game and updates the menu, this page, the plugins and the downloads. If you add the file on github.com, skip this and the maintainer runs it. Until then the check on your pull request says that the lists are out of date, and that's fine.
4. If you like, [add cards and a record](docs/referee.md#use-it-in-your-game), and [add sound](docs/sound.md#add-sound-to-your-game).
5. Open a pull request. A check runs the build and the tests on it, so nothing reaches the players that wasn't made from the files you see. The maintainer raises `version` in `tools/plugin.json` and runs the build, so that installed copies update.

What makes a game work in a chat:

- **Short messages, no board.** Each turn should fit on a phone screen and be answerable in one line.
- **No secrets that only the AI knows.** It doesn't remember a word it "thought of". Let the player keep the secret, put enough in the chat to check the answer, or let the [referee](docs/referee.md) deal it.
- **Put the whole state in `status`**, such as `Question X/8 | Strikes X/3`. The AI reads it from its own last message, so it survives a long chat.
- **Give the AI a reason to beat the player.** Otherwise it lets them win.

## Project layout

There are two layers. `core/` is the console: the rules that every game shares. Each file in `skills/` is one game and nothing else. The build joins them.

```
core/             the bar, the commands and the rules for the tools, written once
skills/           the games, the menu and create-game
server.js         the small program on the player's computer that gives the AI its two tools
referee/          the cards of each game, and the tool that deals them and keeps the record
sound/            music and effects, and the tool that plays them
plugins/          what Claude and Codex install, written by tools/build.py
downloads/        ready-made files to upload, written by tools/build.py
tools/            the build script, the version and the text of the ChatGPT skill
tests/            checks of that program and its tools: node --test tests/server.test.js
.claude-plugin/   tells Claude where the plugin is
.agents/          tells Codex where the plugin is
docs/             the website and the install guides
```

## License

[MIT](LICENSE). The fonts on the website are under the SIL Open Font License. LLM Games isn't affiliated with any AI company.
