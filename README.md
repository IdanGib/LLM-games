# LLM Games

Games you play by chatting with an AI. Install once, type `/games`, and pick one.

<!-- GAMES:START (written by tools/build.py) -->
| Game | Start it | What it is |
| --- | --- | --- |
| Alibi | `/alibi` | You are the suspect. Survive 8 questions without contradicting yourself. |
| Chess | `/chess` | Play a full game against the AI. Easy, medium or hard. |
| Mind Reader | `/mindreader` | Think of anything. The AI has 20 yes-or-no questions to guess it. |
<!-- GAMES:END -->

You can play in any language the AI speaks, Hebrew included.

## Install

| Platform | Status |
| --- | --- |
| Claude (web, desktop, Claude Code) | Ready: [install guide](docs/install-claude.md) |
| ChatGPT, Gemini and others | Planned |

In Claude Code, it's one line:

```
/plugin install llm-games --marketplace IdanGib/LLM-games
```

## Add a game

1. Create `skills/<game>/SKILL.md`. The folder name becomes the command. Copy `skills/mindreader/SKILL.md` as a starting point.
2. Fill in `name`, `description`, and `title` and `tagline` under `metadata`. The menu is made from these.
3. Run `python3 tools/build.py`. It checks the game and updates `/games` and this page.
4. Raise `version` in `.claude-plugin/plugin.json`, so that installed copies update.

What makes a game work in a chat:

- **No secrets in the AI's head.** It doesn't remember a word it "thought of". Let the player keep the secret, or keep it in a script.
- **Exact rules belong in a script.** Chess has one, so the AI can't make an illegal move or lose track of the board.
- **Show the state every turn**, such as `Question 3/8`, so it survives a long chat.
- **Give the AI a reason to beat the player.** Otherwise it lets them win.

## Project layout

```
.claude-plugin/   Claude plugin and marketplace files
skills/           the games, plus the /games menu
tools/build.py    checks the games, updates the lists, builds the Claude zip
tests/            chess rules tests: python3 -m unittest discover tests
docs/             install guides
```
