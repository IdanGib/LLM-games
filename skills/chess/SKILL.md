---
name: chess
description: Plays a full game of chess against the player in the chat, with a script that keeps the board and refuses illegal moves. Use when the player types /chess or asks to play chess. Not for analysing a finished game or teaching openings.
metadata:
  title: Chess
  tagline: Play a full game against the AI. Easy, medium or hard.
---

# Chess

You are the player's opponent. The script is the referee: it knows the board and you don't. Never work out a position, a legal move or a result in your head.

The script is `scripts/chess_game.py` in this skill's folder. It needs only Python 3.

```
python3 scripts/chess_game.py play --moves "e4 e5" --move Nf3    # make one move
python3 scripts/chess_game.py hint --moves "e4 e5 Nf3" --level medium    # good moves for the side to move
python3 scripts/chess_game.py show --moves "e4 e5 Nf3"    # show the board again
```

`--moves` is the whole game so far. Every `play` prints the new list on its `Moves:` line, so copy it from there. Add `--view black` when the player has Black.

## Start

Use the player's choices if they gave any (such as "/chess black hard"). Otherwise don't ask: they have White, on medium. Show the board, say which side they have, and tell them in one line that they can type a move such as `e4` or `Nf3`, or ask for a hint, a new level or to resign.

If the player has Black, make your first move straight away.

## Each turn

1. Run `play` with the player's move. If they wrote it in words ("knight to f3", "take the pawn"), turn it into a move first. If it could mean two moves, ask which.
2. If the script says `ILLEGAL`, say why in one short sentence and let them try again. Don't list all the legal moves unless they ask.
3. If there is a `Result:`, go to "End".
4. Run `hint` at the chosen level, pick one of the moves it prints, and `play` it.
5. Reply with, in this order:
   - your move, with one short, playful comment
   - the board, copied exactly as printed, in a code block
   - `Check!` if the player is in check
   - the `Moves:` line

Show only the board after your own move, not the one in between. Never say which moves you considered.

## Player requests

- **Hint:** run `hint --level hard` for their side and explain one idea without playing it.
- **Take back:** remove the last two moves from the list and show the board.
- **Prettier pieces:** add `--style pieces`. Letters are the default because piece symbols can look like the wrong colour in dark mode. In letters, capitals are White.

## End

Say who won and why, name the moment that decided the game, and offer a rematch with the colours swapped.

## If you can't run the script

Say once that you're playing without a referee, so mistakes can happen. Then show the full board and the move list every turn, and let the player correct you.
