#!/usr/bin/env python3
"""Check the games, refresh the game lists and build the Claude package.

  python3 tools/build.py           update the lists and write dist/
  python3 tools/build.py --check   only check that everything is valid and up to date
"""
import json
import pathlib
import re
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
DIST = ROOT / "dist"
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
    if folder.name != "games" and not (fields.get("title") and fields.get("tagline")):
        problems.append("a game needs metadata: title and tagline")
    if problems:
        raise SystemExit("%s: %s" % (folder.name, "; ".join(problems)))
    return fields


def write_zip(path, files):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for file, inside in files:
            archive.write(file, inside)
    print("built", path.relative_to(ROOT))


def main():
    check = "--check" in sys.argv
    skills = [read_skill(f) for f in sorted(SKILLS.iterdir()) if (f / "SKILL.md").exists()]
    games = [s for s in skills if s["name"] != "games"]
    menu = "".join("%d. **%s** `/%s`: %s\n" % (i, g["title"], g["name"], g["tagline"])
                   for i, g in enumerate(games, 1))
    table = "| Game | Start it | What it is |\n| --- | --- | --- |\n" + "".join(
        "| %s | `/%s` | %s |\n" % (g["title"], g["name"], g["tagline"]) for g in games)
    for path, content in ((SKILLS / "games" / "SKILL.md", menu), (ROOT / "README.md", table)):
        old = path.read_text(encoding="utf-8")
        new = MARK.sub(lambda m: m[1] + content + m[2], old)
        if new != old:
            if check:
                raise SystemExit("%s is out of date: run python3 tools/build.py" % path.name)
            path.write_text(new, encoding="utf-8")
    print("%d games are valid" % len(games))
    if check:
        return
    version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())["version"]
    files = [p for p in sorted(SKILLS.rglob("*")) if p.is_file() and "__pycache__" not in p.parts]
    write_zip(DIST / "claude" / ("llm-games-%s.zip" % version),
              [(p, p.relative_to(ROOT)) for p in [ROOT / ".claude-plugin" / "plugin.json"] + files])


if __name__ == "__main__":
    main()
