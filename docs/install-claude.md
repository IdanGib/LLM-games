# Install in Claude

## Claude app (web or desktop)

1. Open [claude.ai/plugins](https://claude.ai/plugins).
2. Select **Add**, then **Add marketplace**, then **Add from a repository**.
3. Enter `IdanGib/LLM-games`.
4. Find **llm-games** in the list and add it.
5. Start a new chat and type `/games`.

On a personal plan, **Code execution and file creation** must be on, under Settings, Capabilities. Claude needs it for any skill.

On a Team or Enterprise plan, an owner may have to allow plugins first.

### Without GitHub

Download [claude-plugin.zip](https://github.com/IdanGib/LLM-games/raw/main/downloads/claude-plugin.zip). Then choose **Add**, **Upload plugin**, and select the file.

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

Start a new session and type `/games`. If another plugin already uses a name such as `/emoji`, use the full one: `/llm-games:emoji`.

## Update

In the Claude app, open the Plugins page and select **Check for updates** for the marketplace, or turn on **Sync automatically**.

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
