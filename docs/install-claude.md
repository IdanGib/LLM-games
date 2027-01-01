# Install in Claude

One install gives you every game and its sound.

## Claude app (web or desktop)

1. Open [claude.ai/plugins](https://claude.ai/plugins).
2. Select **Add**, then **Add marketplace**, then **Add from a repository**.
3. Enter `IdanGib/LLM-games`.
4. Find **llm-games** in the list and add it too. The marketplace alone brings no games.
5. Start a new chat and type `/llm-games:games`. Typing `/games` and picking it from the list works too.

On a personal plan, **Code execution and file creation** must be on, under Settings, Capabilities. Claude needs it for any skill.

On a Team or Enterprise plan, an owner may have to allow plugins first.

### No games in the chat?

- Look for **llm-games** under **Your plugins**. If it isn't there, do step 4.
- Start a new chat. A chat that was already open doesn't get new games.
- If the marketplace shows an error or an empty list, upload the file below instead.

### Upload a file instead

Download [claude-plugin.zip](https://github.com/IdanGib/LLM-games/raw/main/downloads/claude-plugin.zip). Then choose **Add**, **Upload plugin**, and select the file.

### Sound

The games play music and effects by themselves in the Claude desktop app on a Mac or Windows computer. The first time, Claude may ask whether the game can use `play_sound`. Choose to always allow it. On the web and on phones the games play without sound. [More about sound](sound.md)

It may also ask about `referee`, the helper that deals the cards and remembers your scores. Always allow that one too. [More about the referee](referee.md)

## Claude Code

In a session, one line does it:

```
/plugin install llm-games --marketplace IdanGib/LLM-games
```

On an older version, use the terminal:

```
claude plugin marketplace add IdanGib/LLM-games
claude plugin install llm-games@idangib
```

Start a new session and type `/llm-games:games`.

## Update

In the Claude app, open the Plugins page and select **Check for updates** for the marketplace, or turn on **Sync automatically**.

Don't see the new commands? Start a new chat and type `/llm-games`. A chat that was already open can keep showing the old list.

In Claude Code:

```
claude plugin marketplace update idangib
claude plugin update llm-games@idangib
```

## Remove

```
claude plugin uninstall llm-games@idangib
claude plugin marketplace remove idangib
```

In the Claude app, open the plugin's three-dot menu on the Plugins page and select **Remove**.
