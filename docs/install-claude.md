# Install in Claude

## Claude app (web or desktop)

1. Open [claude.ai/plugins](https://claude.ai/plugins).
2. Select **Add**, then **Add marketplace**, then **Add from a repository**.
3. Enter `IdanGib/LLM-games`.
4. Find **llm-games** in the list and add it.
5. Start a new chat and type `/games`.

Chess runs a small script, so **Code execution and file creation** must be on, under Settings, Capabilities. The other games don't need it.

On a Team or Enterprise plan, an owner may have to allow plugins first.

### Without GitHub

Run `python3 tools/build.py`, then choose **Add**, **Upload plugin**, and select the zip from `dist/claude/`.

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

Start a new session and type `/games`. If another plugin already uses a name such as `/chess`, use the full one: `/llm-games:chess`.

Chess needs Python 3. The first time it runs, Claude Code asks for permission. Choose the option that doesn't ask again, or it will ask on every move.

## Update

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
