# Install in ChatGPT

One install gives you every game.

OpenAI is still rolling skills out to personal accounts. If you don't see the **Skills** tab on the web, use the desktop app.

In ChatGPT you start a skill with `@`, not `/`.

## ChatGPT on the web

1. Download [chatgpt-skill.zip](https://github.com/IdanGib/LLM-games/raw/main/downloads/chatgpt-skill.zip). Don't unzip it.
2. In ChatGPT, open **Plugins**, then the **Skills** tab.
3. Select **Add** (or **Create**), then **Upload from your computer**, and choose the file.
4. ChatGPT scans the skill first. When it's ready, start a new chat, type `@` and pick **llm-games**.

This is one skill that holds every game. To skip the menu, name a game: `@llm-games emoji`.

On a work or school plan, an admin may have to allow skill uploads.

## ChatGPT desktop app

1. Open **Plugins**.
2. In the **Add** (or **Create**) menu, choose **Add marketplace**.
3. Enter `IdanGib/LLM-games` as the source and leave the other fields empty.
4. Install **llm-games** from the new list.
5. Start a new chat, type `@` and pick **games**, **create-game** or any game by its name.

A plugin added this way stays on that computer. For your phone and the web, use the upload above.

## Codex

In a terminal:

```
codex plugin marketplace add IdanGib/LLM-games
codex plugin add llm-games@idangib
```

Start a new session and type `$llm-games:games`.

## Update

- **Web:** download the file again and upload it. If you still have the old skill called **games**, remove it.
- **Codex:** run `codex plugin marketplace upgrade idangib`, then `codex plugin add llm-games@idangib`.

## Remove

- **Web:** open the skill's three-dot menu on the Skills page.
- **Codex:** run `codex plugin remove llm-games@idangib`, then `codex plugin marketplace remove idangib`.
