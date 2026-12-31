#!/usr/bin/env python3
"""Check the games, refresh the game lists and build the files in downloads/.

  python3 tools/build.py           update the lists and the downloads
  python3 tools/build.py --check   only check that everything is valid and up to date
"""
import html
import io
import json
import pathlib
import re
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
SOUND = ROOT / "sound"
DOWNLOADS = ROOT / "downloads"
NOT_GAMES = ("games", "create-game")  # the menu, and the skill that helps people write games
COLORS = ("yellow", "red", "purple", "pink", "blue")
MARK = re.compile(r"(<!-- GAMES:START[^\n]*-->\n).*?(<!-- GAMES:END -->)", re.S)


def read_skill(folder):
    text = (folder / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        raise SystemExit("%s: SKILL.md must start with a --- block" % folder.name)
    fields = dict(re.findall(r"^ *([\w-]+): *(\S.*)$", match[1], re.M))
    problems = []
    if fields.get("name") != folder.name:
        problems.append("name must be the folder's name")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder.name) or len(folder.name) > 64:
        problems.append("name must be lowercase letters, numbers and hyphens, 64 at most")
    if re.search("claude|anthropic", folder.name):
        problems.append("Claude doesn't accept skills with 'claude' or 'anthropic' in the name")
    if not 0 < len(fields.get("description", "")) <= 1024:
        problems.append("description is required, 1024 characters at most")
    if ": " in fields.get("description", "") or ": " in fields.get("tagline", ""):
        problems.append("description and tagline can't contain ': '")
    if folder.name not in NOT_GAMES and not (fields.get("title") and fields.get("tagline")):
        problems.append("a game needs metadata: title and tagline")
    if fields.setdefault("color", "pink") not in COLORS:
        problems.append("color must be one of " + ", ".join(COLORS))
    if problems:
        raise SystemExit("%s: %s" % (folder.name, "; ".join(problems)))
    fields["body"] = text[match.end():].strip() + "\n"
    return fields


def check_sound(games):
    """Sound is optional. sound/<game>/ holds the mp3 files and sounds.json, and the game says when to play them."""
    for folder in sorted(p for p in SOUND.iterdir() if p.is_dir()):
        game = next((g for g in games if g["name"] == folder.name), None)
        if not game:
            raise SystemExit("sound/%s: there is no game with this name" % folder.name)
        settings = json.loads((folder / "sounds.json").read_text(encoding="utf-8"))
        section = re.search(r"^## Sound\n(.*?)(?=^## |\Z)", game["body"], re.S | re.M)
        said = set(re.findall(r"^- `([\w-]+)`:", section[1], re.M)) - {"stop"} if section else set()
        wanted = {name for name, how in settings.items() if not how.get("hidden")}
        problems = ["%s.mp3 is missing" % n for n in settings if not (folder / (n + ".mp3")).exists()]
        problems += ["%s isn't in sounds.json" % f.name for f in sorted(folder.glob("*.mp3")) if f.stem not in settings]
        problems += ["%s is larger than 1.5 MB" % f.name for f in sorted(folder.glob("*.mp3")) if f.stat().st_size > 1500000]
        problems += ["the game's Sound section doesn't mention `%s`" % n for n in sorted(wanted - said)]
        problems += ["the game's Sound section mentions `%s`, which isn't in sounds.json" % n for n in sorted(said - wanted)]
        if problems:
            raise SystemExit("sound/%s: %s" % (folder.name, "; ".join(problems)))


def sticker(game):
    """One game on the website. The picture is docs/site/<game>.webp, or the mascot."""
    art = game["name"] if (ROOT / "docs" / "site" / (game["name"] + ".webp")).exists() else "mascot"
    return (
        '    <article class="lg-sticker" style="--game:var(--%s)"><img class="lg-sticker__art" src="site/%s.webp" alt="" loading="lazy">'
        '<h3 class="lg-sticker__name">%s</h3><p class="lg-sticker__text">%s</p><code class="lg-sticker__command">%s</code></article>\n'
        % (game["color"], art, html.escape(game["title"]), html.escape(game["tagline"]), game["name"]))


def codex_plugin():
    """Codex and the ChatGPT desktop app: the same plugin, with paths written their way."""
    manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    manifest.update(skills="./skills/", mcpServers="./.codex-plugin/mcp.json")
    sound = {"mcpServers": {"sound": {"command": "node", "args": ["sound/server.js"], "cwd": "."}}}
    return {name: json.dumps(content, indent=2, ensure_ascii=False) + "\n"
            for name, content in (("plugin.json", manifest), ("mcp.json", sound))}


def claude_plugin():
    """The whole plugin, for Claude's Upload plugin."""
    files = [ROOT / ".claude-plugin" / "plugin.json", ROOT / ".mcp.json"]
    files += [p for top in (SKILLS, SOUND) for p in sorted(top.rglob("*")) if p.is_file() and "__pycache__" not in p.parts]
    return {str(p.relative_to(ROOT)): p.read_bytes() for p in files}


def chatgpt_skill(games, create):
    """All games in one skill, for apps that take one skill per upload. They can't play sound, so it's left out."""
    text = (ROOT / "tools" / "chatgpt-skill.md").read_text(encoding="utf-8")
    text = text.replace("{titles}", ", ".join(g["title"] for g in games[:-1]) + " and " + games[-1]["title"])
    text = text.replace("{menu}", "".join(
        "%d. **%s**: %s\n" % (i, g["title"], g["tagline"]) for i, g in enumerate(games, 1)))
    text = text.replace("{files}", "".join(
        "- %s: `games/%s.md`\n" % (g["title"], g["name"]) for g in games))
    files = {"games/SKILL.md": text, "games/create-game.md": create["body"]}
    files.update(("games/games/%s.md" % g["name"], re.sub(r"\n## Sound\n.*?(?=^## |\Z)", "", g["body"], flags=re.S | re.M)) for g in games)
    return {name: content.encode("utf-8") for name, content in files.items()}


def make_zip(files):
    """The same files always give the same bytes, so git shows only real changes."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name, content in files.items():
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            archive.writestr(info, content)
    return out.getvalue()


def main():
    check = "--check" in sys.argv
    skills = [read_skill(f) for f in sorted(SKILLS.iterdir()) if (f / "SKILL.md").exists()]
    games = [s for s in skills if s["name"] not in NOT_GAMES]
    check_sound(games)
    create = next(s for s in skills if s["name"] == "create-game")
    menu = "".join("%d. **%s** `/%s`: %s\n" % (i, g["title"], g["name"], g["tagline"])
                   for i, g in enumerate(games, 1))
    table = "| Game | Start it | What it is |\n| --- | --- | --- |\n" + "".join(
        "| %s | `/%s` | %s |\n" % (g["title"], g["name"], g["tagline"]) for g in games)
    for path, content in (
            (SKILLS / "games" / "SKILL.md", menu), (ROOT / "README.md", table),
            (ROOT / "docs" / "index.html", "".join(map(sticker, games)))):
        old = path.read_text(encoding="utf-8")
        new = MARK.sub(lambda m: m[1] + content + m[2], old)
        if new != old:
            if check:
                raise SystemExit("%s is out of date: run python3 tools/build.py" % path.name)
            path.write_text(new, encoding="utf-8")
    for name, content in codex_plugin().items():
        path = ROOT / ".codex-plugin" / name
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            if check:
                raise SystemExit(".codex-plugin/%s is out of date: run python3 tools/build.py" % name)
            path.parent.mkdir(exist_ok=True)
            path.write_text(content, encoding="utf-8")
    for name, files in (("claude-plugin.zip", claude_plugin()), ("chatgpt-skill.zip", chatgpt_skill(games, create))):
        path, new = DOWNLOADS / name, make_zip(files)
        if not path.exists() or path.read_bytes() != new:
            if check:
                raise SystemExit("downloads/%s is out of date: run python3 tools/build.py" % name)
            DOWNLOADS.mkdir(exist_ok=True)
            path.write_bytes(new)
            print("built downloads/" + name)
    print("%d games are valid and up to date" % len(games))


if __name__ == "__main__":
    main()
