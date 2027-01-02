# Sound

The games have music and sound effects. They play by themselves when the game calls for them: a jazz loop during an interrogation, a hit when you contradict yourself, a cash register when the price drops. There is nothing to start, because the sound comes with the games.

## Where it plays

| App | Sound |
| --- | --- |
| Claude desktop app on Mac or Windows | Yes, while the app is open on that computer |
| Claude Code and Codex, on your own computer | Yes |
| ChatGPT desktop app | Not tested yet |
| Any app on the web or on a phone | No. The games play the same, without sound |

The sound needs [Node.js](https://nodejs.org) on the computer. If you hear nothing, install it and restart the app. On Linux it also needs `ffplay` or `mpv`.

The first time, the app may ask whether the game can use `play_sound`, because it plays sound on your computer and saves the volume there. Choose to always allow it, and it won't ask in the middle of a game.

During a game you can say "quieter", "louder" or "no sound". The volume is remembered for next time, in a small file called `.llm-games.json` in your home folder. The music also stops when you pause, and after 15 minutes without a move. It comes back with the game's next sound.

It works offline. The tool is [one short file](../sound/sound.js) that plays the files in this repo. Apart from the volume, it saves nothing. It runs in the same [small program](../server.js) as [the referee](referee.md).

## Add sound to your game

Sound is optional. Finish the game first, then add:

1. **The files.** Make a folder `sound/<game>/` with one mp3 per sound, each under 1.5 MB. A music loop of 30 to 90 seconds and three or four short effects are plenty. Use only sounds you made or may share under the MIT license.
2. **How to play them.** Add `sound/<game>/sounds.json`:

   ```json
   {
     "music": { "loop": true },
     "hit": { "pause": 4 },
     "ping": {},
     "win": { "end": true }
   }
   ```

   - `loop`: repeats until the game ends.
   - `pause`: the music stops for this many seconds, then comes back.
   - `end`: the music stops for good.
   - `volume`: from 0 to 1. Without it, music plays at 0.5 and effects at 0.95.
3. **When to play them.** End `skills/<game>/SKILL.md` with a `## Sound` section. Copy it from another game, such as [Alibi](../skills/alibi/SKILL.md), and write one line for each sound, 160 characters at most, that says which message it belongs to. Leave out `music` and stopping: every game gets those from [core/sound.md](../core/sound.md).
4. Run `python3 tools/build.py`. It checks that the files, the settings and the game agree.

The sounds in this repo were made with code for this project, and are under the MIT license like everything else here.
