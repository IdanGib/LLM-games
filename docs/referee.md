# The referee

An AI can't roll fair dice, can quietly change a secret, and forgets the score when the chat ends. The referee does that for it. It's a small helper that comes with the games and works in the background:

- **New every time.** It deals the crime, the car or the movie at random, and a card doesn't come back until the whole pile was used.
- **Fair.** The AI gets its secret before the round starts, so it can't change the answer later.
- **It remembers.** Wins and best scores stay for your next chat.

There is nothing to start.

## Where it works

| App | Referee |
| --- | --- |
| Claude desktop app, Claude Code and Codex, on your own computer | Yes |
| ChatGPT desktop app, and Claude on the web or a phone | Not tested yet |
| ChatGPT on the web or a phone | No |

Without it the games play the same, and the AI makes everything up by itself.

It needs [Node.js](https://nodejs.org) on the computer, like [the sound](sound.md). The first time, the app may ask whether the game can use `referee`. Choose to always allow it.

Emoji Duel's titles are hidden from you, but not locked away: someone who opens the details of the tool and decodes them can read them.

It works offline. The tool is [one short file](../referee/referee.js), and it runs in the same [small program](../server.js) as the sound. It saves your wins, best scores and used cards in a small file called `.llm-games-records.json` in your home folder. Delete that file to start from zero.

## Use it in your game

Optional. Finish the game first, and make sure it also works without the referee.

1. **Add `referee/<game>.json`:**

   ```json
   {
     "secret": true,
     "best": "lowest",
     "cards": {
       "animal": { "from": ["a shy giraffe", "..."] },
       "clue": { "deal": 2, "from": ["..."] }
     }
   }
   ```

   - `cards`: the piles. Each round gets one card from every pile, or as many as `deal` says. Add enough for at least 3 rounds, and 20 or more to keep it fresh.
   - `secret`: the cards reach the AI in Base64, so that the player doesn't read them by accident.
   - `best`: keep a best score, `lowest` or `highest`. A score is a plain number, 0 or more.

   All of them are optional. With only `{}`, the referee counts wins.
2. **Say what it means.** Add a `## Referee` section to `skills/<game>/SKILL.md`, before `## Sound`:

   ```
   ## Referee

   - `cards`: what each pile is for, and when to use it.
   - `won`: when the player wins.
   - `score`: which number counts.
   ```

   Leave out `cards` or `score` if the game doesn't have them. For dice, add a line such as "`roll`: two dice at the start of every turn". When to call it comes from [core/referee.md](../core/referee.md).
3. Run `python3 tools/build.py`. It checks that the cards and the game agree.
