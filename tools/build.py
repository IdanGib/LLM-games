#!/usr/bin/env python3
"""Check the games, refresh the game lists and build plugins/ and downloads/.

  python3 tools/build.py           update the lists, the plugins and the downloads
  python3 tools/build.py --check   only check that everything is valid and up to date
"""
import html
import io
import json
import pathlib
import re
import shutil
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
CORE = ROOT / "core"  # layer 1: the rules that every game shares
SKILLS = ROOT / "skills"  # layer 2: the games, plus the menu and create-game
SOUND = ROOT / "sound"
REFEREE = ROOT / "referee"
SERVER = ROOT / "server.js"  # the one program that offers the referee and the sound to the app
DOWNLOADS = ROOT / "downloads"
PLUGINS = ROOT / "plugins"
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
    if len(fields.get("title", "")) > 40:
        problems.append("title is 40 characters at most")
    if folder.name not in NOT_GAMES:
        status = fields.get("status", "")
        if not re.search(r"\bX\b", status.replace("$X", "X")) or len(status) > 60 or "`" in status:
            problems.append("a game needs metadata: status, such as Question X/8 | Strikes X/3, 60 characters at most")
        if re.search(r"play_sound|llm-games:|^#+ Session", text, re.M):
            problems.append("the status bar, the menu and the tools come from core/, so leave them out")
    if fields.setdefault("color", "pink") not in COLORS:
        problems.append("color must be one of " + ", ".join(COLORS))
    if problems:
        raise SystemExit("%s: %s" % (folder.name, "; ".join(problems)))
    fields["head"] = match[0]
    fields["body"] = text[match.end():].strip() + "\n"
    return fields


def section(game, title):
    """The part of a game file under "## Sound" or "## Referee", or nothing."""
    found = re.search(r"^## %s\n(.*?)(?=^## |\Z)" % title, game["body"], re.S | re.M)
    return found[1].strip() if found else ""


def check_referee(games):
    """The referee is optional. referee/<game>.json holds the cards, and the game says what they mean and who won."""
    for path in sorted(REFEREE.glob("*.json")):
        game = next((g for g in games if g["name"] == path.stem), None)
        if not game:
            raise SystemExit("referee/%s: there is no game with this name" % path.name)
        settings = json.loads(path.read_text(encoding="utf-8"))
        said = set(re.findall(r"^- `([\w-]+)`:", section(game, "Referee"), re.M))
        wanted = {"won"} | ({"cards"} if settings.get("cards") else set()) | ({"score"} if settings.get("best") else set())
        problems = ["unknown setting %s" % n for n in sorted(set(settings) - {"cards", "secret", "best"})]
        if settings.get("best") not in (None, "lowest", "highest"):
            problems.append("best must be lowest or highest")
        if not isinstance(settings.get("secret", False), bool):
            problems.append("secret must be true or false")
        for name, pile in settings.get("cards", {}).items():
            cards, deal = pile.get("from", []), pile.get("deal", 1)
            if not isinstance(cards, list) or type(deal) is not int or deal < 1:
                problems.append("%s needs a list of cards in from, and deal must be a whole number, 1 or more" % name)
                continue
            if len(cards) < 3 * deal or not all(isinstance(c, str) and 0 < len(c) <= 120 for c in cards):
                problems.append("%s needs cards for at least 3 rounds, 120 characters each at most" % name)
            problems += ["%s has the card twice: %s" % (name, c) for c in sorted({c for c in cards if cards.count(c) > 1})]
        problems += ["the game's Referee section doesn't mention `%s`" % n for n in sorted(wanted - said)]
        problems += ["the game's Referee section mentions `%s`, which the settings don't have" % n for n in sorted(said - wanted - {"roll"})]
        if problems:
            raise SystemExit("referee/%s: %s" % (path.name, "; ".join(problems)))
    for game in games:
        if section(game, "Referee") and not (REFEREE / (game["name"] + ".json")).exists():
            raise SystemExit("%s: a game with a Referee section needs referee/%s.json" % (game["name"], game["name"]))


def check_sound(games):
    """Sound is optional. sound/<game>/ holds the mp3 files and sounds.json, and the game says when to play them."""
    for folder in sorted(p for p in SOUND.iterdir() if p.is_dir()):
        game = next((g for g in games if g["name"] == folder.name), None)
        if not game:
            raise SystemExit("sound/%s: there is no game with this name" % folder.name)
        settings = json.loads((folder / "sounds.json").read_text(encoding="utf-8"))
        if not all(isinstance(how, dict) for how in settings.values()):
            raise SystemExit("sound/%s: every sound in sounds.json needs its settings in { }" % folder.name)
        lines = re.findall(r"^- `([\w-]+)`:(.*)$", section(game, "Sound"), re.M)
        said = {name for name, _ in lines}
        wanted = {name for name, how in settings.items() if not how.get("hidden")} - {"music"}
        problems = ["%s.mp3 is missing" % n for n in settings if not (folder / (n + ".mp3")).exists()]
        for name, how in settings.items():
            problems += ["%s has the unknown setting %s" % (name, k) for k in sorted(set(how) - {"loop", "intro", "hidden", "pause", "end", "volume"})]
            if "intro" in how and how["intro"] not in settings:
                problems.append("%s starts with %s, which isn't in sounds.json" % (name, how["intro"]))
            if "pause" in how and not (type(how["pause"]) in (int, float) and 0 < how["pause"] <= 60):
                problems.append("%s: pause is a number of seconds, 60 at most" % name)
            if "volume" in how and not (type(how["volume"]) in (int, float) and 0 <= how["volume"] <= 1):
                problems.append("%s: volume is from 0 to 1" % name)
        # One short line per sound, so that there is no doubt which message it belongs to.
        problems += ["the Sound line for `%s` is longer than 160 characters" % name for name, rest in lines if len(rest) > 160]
        problems += ["%s isn't in sounds.json" % f.name for f in sorted(folder.glob("*.mp3")) if f.stem not in settings]
        problems += ["%s is larger than 1.5 MB" % f.name for f in sorted(folder.glob("*.mp3")) if f.stat().st_size > 1500000]
        problems += ["the game's Sound section doesn't mention `%s`" % n for n in sorted(wanted - said)]
        problems += ["the game's Sound section mentions `%s`, which isn't in sounds.json" % n for n in sorted(said - wanted)]
        if problems:
            raise SystemExit("sound/%s: %s" % (folder.name, "; ".join(problems)))


def full_game(game, tools=True):
    """What the AI reads: the game's own rules, then the shared ones with this game's name and status filled in."""
    rules = re.sub(r"^## (Referee|Sound)\n.*?(?=^## |\Z)", "", game["body"], flags=re.S | re.M)
    text = rules.strip() + "\n\n" + (CORE / "session.md").read_text(encoding="utf-8").strip() + "\n"
    lines, moments = section(game, "Referee"), section(game, "Sound")
    if tools and lines:
        text += "\n" + (CORE / "referee.md").read_text(encoding="utf-8").strip().replace("{lines}", lines) + "\n"
    if tools and moments:
        if (SOUND / game["name"] / "music.mp3").exists():
            moments = "- `music`: the first message of every round, and after **continue**. It loops by itself.\n" + moments
        text += "\n" + (CORE / "sound.md").read_text(encoding="utf-8").strip().replace("{moments}", moments) + "\n"
    return text.replace("{name}", game["name"]).replace("{status}", game["status"])


def commands():
    """One skill per command. What each one does is written once, under "### Commands" in core/session.md."""
    section = (CORE / "session.md").read_text(encoding="utf-8").split("### Commands\n")[1]
    template = (CORE / "command.md").read_text(encoding="utf-8")
    found = {}
    for name, rule in re.findall(r"^- \*\*([a-z]+):\*\* (.+)$", section, re.M):
        text = template.replace("{command}", name).replace("{title}", name.capitalize())
        found[name] = text.replace("{summary}", rule.split(". ")[0].rstrip(".")).replace("{rule}", rule)
    return found


def sticker(game):
    """One game on the website. The picture is docs/site/<game>.webp, or the mascot."""
    art = game["name"] if (ROOT / "docs" / "site" / (game["name"] + ".webp")).exists() else "mascot"
    return (
        '    <article class="lg-sticker" style="--game:var(--%s)"><img class="lg-sticker__art" src="site/%s.webp" alt="" loading="lazy">'
        '<h3 class="lg-sticker__name">%s</h3><p class="lg-sticker__text">%s</p><code class="lg-sticker__command">%s</code></article>\n'
        % (game["color"], art, html.escape(game["title"]), html.escape(game["tagline"]), game["name"]))


def as_json(content):
    return (json.dumps(content, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def plugin(app, games):
    """All games, the commands, the referee and the sound for one app. Each app has a folder of its own, so none reads another's settings."""
    manifest = json.loads((ROOT / "tools" / "plugin.json").read_text(encoding="utf-8"))
    if app == "claude":
        server = {"command": "node", "args": ["${CLAUDE_PLUGIN_ROOT}/" + SERVER.name]}
        files = {".claude-plugin/plugin.json": as_json(manifest), ".mcp.json": as_json({"mcpServers": {manifest["name"]: server}})}
    else:
        server = {"command": "node", "args": [SERVER.name], "cwd": "."}
        manifest.update(skills="./skills/", mcpServers="./.codex-plugin/mcp.json")
        files = {".codex-plugin/plugin.json": as_json(manifest), ".codex-plugin/mcp.json": as_json({"mcpServers": {manifest["name"]: server}})}
    paths = [ROOT / "LICENSE", ROOT / "tools" / "plugin-readme.md", SERVER]
    paths += [p for top in (SKILLS, REFEREE, SOUND) for p in sorted(top.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"]
    files.update((p.relative_to(ROOT).as_posix(), p.read_bytes()) for p in paths)
    files["README.md"] = files.pop("tools/plugin-readme.md")
    files.update(("skills/%s/SKILL.md" % g["name"], (g["head"] + "\n" + full_game(g)).encode("utf-8")) for g in games)
    files.update(("skills/%s/SKILL.md" % name, text.encode("utf-8")) for name, text in commands().items())
    if app == "codex":  # Codex starts a skill with $, and the ChatGPT desktop app with @
        for name in [n for n in files if n.endswith("SKILL.md")]:
            files[name] = files[name].decode("utf-8").replace("`/llm-games:", "`$llm-games:").encode("utf-8")
        menu = files["skills/games/SKILL.md"].decode("utf-8")
        files["skills/games/SKILL.md"] = menu.replace("Keep the commands exactly as they are.", "Keep the commands as they are, but in the ChatGPT app start them with `@`.").encode("utf-8")
    return files


def write_plugin(app, files, check):
    folder = PLUGINS / app
    old = {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()} if folder.exists() else {}
    if old == files:
        return
    if check:
        raise SystemExit("plugins/%s is out of date: run python3 tools/build.py" % app)
    if folder.exists():
        shutil.rmtree(folder)
    for name, content in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(content)
    print("built plugins/" + app)


def chatgpt_skill(games, create):
    """All games in one skill, for apps that take one skill per upload. They can't run the referee or the sound, so both are left out."""
    text = (ROOT / "tools" / "chatgpt-skill.md").read_text(encoding="utf-8")
    text = text.replace("{titles}", ", ".join(g["title"] for g in games[:-1]) + " and " + games[-1]["title"])
    text = text.replace("{menu}", "".join(
        "%d. **%s**: %s\n" % (i, g["title"], g["tagline"]) for i, g in enumerate(games, 1)))
    text = text.replace("{files}", "".join(
        "- %s: `games/%s.md`\n" % (g["title"], g["name"]) for g in games))
    files = {"llm-games/SKILL.md": text, "llm-games/create-game.md": create["body"]}
    for g in games:  # no separate skills here, so the player writes the word, or @llm-games and the word
        text = full_game(g, tools=False).replace("`/llm-games: ", "`").replace("`/llm-games:pause`", "`@llm-games pause`")
        files["llm-games/games/%s.md" % g["name"]] = text
    return {name: content.encode("utf-8") for name, content in files.items()}


def make_zip(files):
    """The same files always give the same bytes, so git shows only real changes."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for name, content in files.items():
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3  # the same bytes on Windows too
            info.external_attr = 0o644 << 16
            archive.writestr(info, content)
    return out.getvalue()


def main():
    check = "--check" in sys.argv
    skills = [read_skill(f) for f in sorted(SKILLS.iterdir()) if (f / "SKILL.md").exists()]
    games = [s for s in skills if s["name"] not in NOT_GAMES]
    clash = {g["name"] for g in games} & set(commands())
    if clash:
        raise SystemExit("%s is the name of a command, so a game can't use it" % ", ".join(sorted(clash)))
    check_referee(games)
    check_sound(games)
    create = next(s for s in skills if s["name"] == "create-game")
    menu = "".join("%d. **%s** `/llm-games:%s`: %s\n" % (i, g["title"], g["name"], g["tagline"])
                   for i, g in enumerate(games, 1))
    table = "| Game | Start it | What it is |\n| --- | --- | --- |\n" + "".join(
        "| %s | `/llm-games:%s` | %s |\n" % (g["title"], g["name"], g["tagline"]) for g in games)
    for path, content in (
            (SKILLS / "games" / "SKILL.md", menu), (ROOT / "README.md", table),
            (ROOT / "docs" / "index.html", "".join(map(sticker, games)))):
        old = path.read_text(encoding="utf-8")
        new = MARK.sub(lambda m: m[1] + content + m[2], old)
        if new != old:
            if check:
                raise SystemExit("%s is out of date: run python3 tools/build.py" % path.name)
            path.write_text(new, encoding="utf-8")
    for app in ("claude", "codex"):
        write_plugin(app, plugin(app, games), check)
    for name, files in (("claude-plugin.zip", plugin("claude", games)), ("chatgpt-skill.zip", chatgpt_skill(games, create))):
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
