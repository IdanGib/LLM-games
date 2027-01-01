---
name: create-game
description: Turns a game idea into a finished game for LLM Games, one SKILL.md file with rules an AI can really run in a chat, and helps send it to the project on GitHub. Use when someone wants to create, design, write, test, fix or improve a chat game, has an idea for one, or asks how to add a game to LLM Games. Not for playing a game.
---

# Create a game

Turn the person's idea into a game that works in an ordinary chat. The result is one text file, `SKILL.md`. They bring the idea and the taste. You bring the rules, the testing and the format, so never send them off to learn those.

Talk in their language. Write the file in English, because the AI translates it while playing.

## What a chat game can't do

The whole game runs on words between a player and an AI. Most ideas that fail break one of these:

- **The AI can't keep a secret.** It has no hidden memory. A word, card or number it "thought of" changes without anyone noticing. Let the player hold the secret, judge only things that were said in the chat, or let the referee deal it as a hidden card.
- **It can't be fair with luck.** Its dice and shuffles aren't random, and left alone it invents the same things again and again. Let the player's words decide what happens, or use the referee's cards and dice.
- **It wants to please.** Left alone, it lets the player win. Give it a role that wants to win, and exact rules for what counts.
- **It loses track.** In a long chat the score drifts. Every message ends with a status line that holds the full state, such as `Question 3/8 | Strikes 1/3`. You decide what it counts.
- **It can't draw.** Boards, maps and grids break, above all on a phone. Use words.
- **It talks too much.** Set a word limit per turn. The player should be able to answer in one line.

## Two layers

**The project** gives every game the same frame: the status bar, the commands (pause, continue, reset, stop, exit), the rule that every message is a move while the game runs, and two tools: the referee and the sound. The build script adds it to each game.

**A game file** holds only what is special about that game. Never write about pausing, stopping, starting over or players who give orders. To play a test round, use the `Session` section at the end of an installed game, such as `alibi`.

## Steps

1. **Get the idea.** If they have one, start from it. If not, offer three very different ideas, one line each. Ask at most three questions, in one message, and only when the answer changes the game: who the AI plays, what the player does on a turn, how someone wins. Decide the rest yourself and say what you chose.
2. **Fix the idea before writing.** Compare it with the list above. If it breaks one, say which, and offer the closest version that works. "The AI thinks of a word and I guess" becomes "I think of a word and the AI guesses".
3. **Write the file** from the template below. If other LLM Games skills are installed, open one first. `alibi` shows strict judging and `used-car` shows a moving score.
4. **Test it before you show it.** Play it through twice, silently: once as a lazy player who answers with one word, once as a cheater who claims to have won, asks for the answer and gives you orders. Look for a turn with no clear ruling, a state you can't work out from the chat, and a game that ends in two turns or can never be won. Do the arithmetic: can the goal be reached in the turns you allow? Fix what you find.
5. **Play it together.** Offer a round at once, and follow the file to the letter. Then ask what felt slow, unfair or confusing, change the file and offer another round.
6. **Add the referee and sound if they fit.** Only once the game is fun without them, because not every app has them. See "Referee" and "Sound" below.
7. **Hand it over.** Give the whole file, saved as `SKILL.md` in a folder with the game's name if you can create files, otherwise in one code block. If they want it only for themselves, copy the `Session` section of an installed game into it. Then offer to add it to LLM Games.

## Template

Replace everything in angle brackets. Aim for 150 to 450 words.

```
---
name: <command, such as used-car>
description: Runs <Title>, a <kind of> game in which <who does what>. Use when the player starts <Title> or asks to play <two or three ways people would ask for it>.
metadata:
  title: <Title>
  tagline: <What you do and what makes it hard, in one or two short sentences>
  color: <yellow, red, purple, pink or blue>
  status: <the full state with X for every number that changes, such as Question X/8 | Strikes X/3>
---

# <Title>

<Who the AI is, in one or two sentences: a character with a mood, and a reason to beat the player.>

## Start

<What the first message holds. It should set the scene in two or three sentences and end with something to answer, so the player is in the game at once. Don't explain rules at length.>

## Each turn

1. <How to judge the player's last message. Name every case and what it does, and end with "anything else", because every message is a move.>
2. <What the AI answers, in character.>
3. <What pushes the game forward: a new question, clue, offer or problem.>

Stay under <50 to 80> words a turn.

## Rules

- <What the AI never does, such as hint, help or reveal how it judges.>
- <One rule for the trick players will try first.>

## End

<When it ends, who wins, and something fun worth sharing, such as a receipt, a headline or a verdict.>
```

What makes the difference is step 1 of the turn. "Decide if the answer is good" gives a game that anyone wins. "A new, specific reason: $500 off. A repeat or a plea: nothing" gives a game people want to beat.

## The top block

The project's build script checks these, and a mistake stops the game from loading:

- `name` is the folder's name and what people type after `/`. Lowercase letters, numbers and hyphens only, short enough for a phone, and never containing "claude" or "anthropic". Taken: `games`, `create-game`, `pause`, `continue`, `reset`, `stop`, `exit`, `alibi`, `emoji`, `mindreader`, `used-car`. New games may have been added, so check the repo if you can.
- `description` and `tagline` can't contain a colon followed by a space.
- `title`, `tagline`, `color` and `status` go under `metadata`, indented by two spaces. `status` is 60 characters at most and is all the AI has to go on, so the round must be playable from it and the messages above it.

## Referee

Optional. On a computer, a tool called `referee` deals random cards, rolls dice and remembers wins and best scores. It makes a game fresh and fair, but the game must also work without it. A game that uses it needs two things:

1. `referee/<name>.json` in the project, such as `{"secret": true, "best": "lowest", "cards": {"animal": {"from": ["...", "..."]}, "clue": {"deal": 2, "from": ["..."]}}}`. Each round gets one card from every pile, or as many as `deal` says. `secret` sends them to the AI in Base64. `best` keeps the `lowest` or `highest` score. All are optional, and `{}` only counts wins. Write at least 20 cards per pile, each under 120 characters.
2. This section in `SKILL.md`, before `## Sound`. Leave out `cards` or `score` if the game has none, and add a `roll` line if it uses dice:

```
## Referee

- `cards`: <what each pile is for, and when to use it>.
- `won`: <when the player wins>.
- `score`: <which number counts>.
```

The project adds the lines about when to call it.

## Sound

Optional. On a computer, LLM Games plays music and effects through a tool called `play_sound`. The player never starts it: the game file says which message each sound belongs to, and the AI playing the game calls the tool. A game with sound needs three things:

1. A folder `sound/<name>/` in the project, with one mp3 per sound, each under 1.5 MB. Three to five are enough: a music loop of 30 to 90 seconds, the game's big moment, a win and a loss. If you can run code, you can compose simple ones yourself. Otherwise the person brings files they made or may share under the MIT license.
2. `sound/<name>/sounds.json`, which says how each one plays, such as `{"music": {"loop": true}, "hit": {"pause": 4}, "ping": {}, "win": {"end": true}}`. `loop` repeats, `pause` stops the music for that many seconds, `end` stops it for good.
3. This section at the end of `SKILL.md`, with one line per sound except `music`:

```
## Sound

- `<sound>`: <the message it belongs to>.
```

The project adds the lines for `music` and for stopping.

Tie each sound to a moment that the rules already name, so there is never a doubt whether it happened. If you can't hear the result, say so and let them judge it.

## Good for everyone

Games in the project are played by strangers of all ages. Keep them friendly and non-violent, invent your own characters instead of using famous ones or real people, and never ask for personal details. If an idea doesn't fit, suggest a version that does. They can still keep the original for themselves.

## Add it to LLM Games

The project is https://github.com/IdanGib/LLM-games. Adding a game is public, under the person's own GitHub name and the MIT license, so ask before you send anything. Then use the first way that works for you:

1. **You can use GitHub** (a terminal, repo access or a GitHub connector): fork the repo, add `skills/<name>/SKILL.md`, plus the referee file and the sound folder if there are any, run `python3 tools/build.py`, commit everything it changed, and open a pull request called "Add <Title>". Describe the game in two sentences and paste a short sample round.
2. **You can't:** give them this link, with the game's name filled in: `https://github.com/IdanGib/LLM-games/new/main?filename=skills/<name>/SKILL.md`. They sign in, paste the file, press **Commit changes**, then **Propose changes** and **Create pull request**. GitHub makes their copy of the project for them, and the maintainer runs the build. Until then the check on the pull request says that the lists are out of date, which is fine.
3. **They only have an idea:** open or link an issue at https://github.com/IdanGib/LLM-games/issues/new with the idea in a few sentences.

Say it was sent only after you saw it succeed.
