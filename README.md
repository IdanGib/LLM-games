# LLM Games

Small, silly games you play by chatting with an AI. Install once, open the games menu, and pick one.

**[See the games](https://idangib.github.io/LLM-games/)**

<!-- GAMES:START (written by tools/build.py) -->
| Game | Start it | What it is |
| --- | --- | --- |
| Alibi | `/alibi` | You are the suspect. Survive 8 questions without contradicting yourself. |
| Emoji Duel | `/emoji` | Guess the movie from the emojis, then send your own and try to stump the AI. |
| Mind Reader | `/mindreader` | Think of anything. The AI has 20 yes-or-no questions to guess it. |
| Used Car | `/used-car` | Talk the seller down to half the price. He has an answer for everything. |
<!-- GAMES:END -->

You can play in any language the AI speaks, Hebrew included.

## Install

| Platform | Status |
| --- | --- |
| Claude (web, desktop, Claude Code) | Ready: [install guide](docs/install-claude.md) |
| ChatGPT (web, desktop) and Codex | Ready: [install guide](docs/install-chatgpt.md) |
| Gemini and others | Planned |

You start a game with `/emoji` in Claude, `@emoji` in ChatGPT and `$emoji` in Codex.

## Add a game

**The easy way:** type `/create-game` in Claude (`@create-game` or `@games` in ChatGPT, `$create-game` in Codex) and describe your idea. The AI writes the game, tests it, plays it with you and helps you send it here. You don't need to know how to code.

**By hand:**

1. Create `skills/<game>/SKILL.md`. The folder name becomes the command. Copy `skills/mindreader/SKILL.md` as a starting point.
2. Fill in `name`, `description`, and `title`, `tagline` and `color` under `metadata`. The menu and the website are made from these. `pink` is the only color not used yet, and sharing a color is fine.
   For a character on the website, add a cut-out picture at `docs/site/<game>.webp`. Without one, the game gets the mascot.
3. Run `python3 tools/build.py`. It checks the game and updates the menu, this page and the downloads. If you add the file on github.com, skip this and the maintainer runs it.
4. Open a pull request. The maintainer raises `version` in `.claude-plugin/plugin.json`, so that installed copies update.

What makes a game work in a chat:

- **Short messages, no board.** Each turn should fit on a phone screen and be answerable in one line.
- **No secrets that only the AI knows.** It doesn't remember a word it "thought of". Let the player keep the secret, or put enough in the chat to check the answer.
- **Show the state every turn**, such as `Question 3/8`, so it survives a long chat.
- **Give the AI a reason to beat the player.** Otherwise it lets them win.

## Project layout

```
.claude-plugin/   Claude plugin and marketplace files
skills/           the games, the menu and create-game
downloads/        ready-made files to upload, written by tools/build.py
tools/            the build script and the text of the ChatGPT skill
docs/             the website and the install guides
```

## License

[MIT](LICENSE). The fonts on the website are under the SIL Open Font License. LLM Games isn't affiliated with any AI company.
