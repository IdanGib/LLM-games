// The sound of LLM Games: a small local MCP server with one tool, play_sound.
// It plays the files in sound/<game>/ through this computer's speakers. No network, no dependencies.
//
// When to play each sound is written in the game itself, under "## Sound" in its SKILL.md.
// How to play it is in sound/<game>/sounds.json: loop, pause (seconds without music), end (stops the music), volume.
const { spawn } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

const VERSION = "1.1.0";
const QUIET_AFTER = 15 * 60 * 1000; // music never plays on after a game that was left open
const SKILLS = path.join(__dirname, "..", "skills");

const SETTINGS = path.join(os.homedir(), ".llm-games.json"); // only the volume, so that it lasts between games

let volume = 0.7;
try {
  const saved = JSON.parse(fs.readFileSync(SETTINGS, "utf8")).volume;
  if (saved >= 0 && saved <= 100) volume = saved / 100;
} catch { /* nothing saved yet */ }

const running = new Set();
let music = null; // { game, name, child } while a loop is on
let timers = [];

const fileOf = (game, name) => path.join(__dirname, game, name + ".mp3");

function readGames() {
  const games = {};
  for (const id of fs.readdirSync(__dirname).sort()) {
    const settings = path.join(__dirname, id, "sounds.json");
    const skill = path.join(SKILLS, id, "SKILL.md");
    if (!fs.existsSync(settings) || !fs.existsSync(skill)) continue;
    const text = fs.readFileSync(skill, "utf8");
    const section = text.split(/^## Sound\r?\n/m)[1]?.split(/^## /m)[0] ?? "";
    games[id] = {
      title: text.match(/^ *title: *(.+)$/m)?.[1].trim() ?? id,
      moments: section.split(/\r?\n/).filter((line) => line.startsWith("- `")),
      sounds: JSON.parse(fs.readFileSync(settings, "utf8")),
    };
  }
  return games;
}

// Without speakers (Claude's cloud, a server) the tool isn't offered, and the games simply run without sound.
function findPlayer() {
  if (process.platform === "darwin") return "afplay";
  if (process.platform === "win32") return "powershell";
  const run = process.env.XDG_RUNTIME_DIR || "/nonexistent";
  const speakers = process.env.PULSE_SERVER || ["/dev/snd/timer", run + "/pulse/native", run + "/pipewire-0"].some((p) => fs.existsSync(p));
  const dirs = (process.env.PATH || "").split(path.delimiter);
  return speakers ? ["ffplay", "mpv"].find((name) => dirs.some((dir) => dir && fs.existsSync(path.join(dir, name)))) : undefined;
}

const games = readGames();
const player = findPlayer();

function start(file, loudness, done) {
  const level = Math.max(0, Math.min(1, loudness * volume));
  const percent = String(Math.round(level * 100));
  let command, args, env = process.env;
  if (player === "afplay") [command, args] = ["/usr/bin/afplay", ["-v", level.toFixed(2), file]];
  else if (player === "ffplay") [command, args] = ["ffplay", ["-nodisp", "-autoexit", "-loglevel", "quiet", "-volume", percent, file]];
  else if (player === "mpv") [command, args] = ["mpv", ["--no-video", "--really-quiet", "--volume=" + percent, file]];
  else {
    env = { ...process.env, SOUND_FILE: file, SOUND_LEVEL: level.toFixed(2) };
    [command, args] = ["powershell.exe", ["-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden", "-Command",
      "Add-Type -AssemblyName PresentationCore; $p = New-Object System.Windows.Media.MediaPlayer; " +
      "$p.Open([Uri]$env:SOUND_FILE); $n = 0; while (-not $p.NaturalDuration.HasTimeSpan -and $n -lt 60) { Start-Sleep -Milliseconds 50; $n++ }; " +
      "$p.Volume = [double]::Parse($env:SOUND_LEVEL, [Globalization.CultureInfo]::InvariantCulture); $p.Play(); " +
      "if ($p.NaturalDuration.HasTimeSpan) { Start-Sleep -Milliseconds ([int]$p.NaturalDuration.TimeSpan.TotalMilliseconds + 100) }"]];
  }
  const child = spawn(command, args, { stdio: "ignore", windowsHide: true, env });
  running.add(child);
  const end = (ok) => { if (running.delete(child) && done) done(ok); };
  child.on("error", () => end(false));
  child.on("exit", (code) => end(code === 0));
  return child;
}

function wait(ms, action) {
  const timer = setTimeout(() => { timers = timers.filter((t) => t !== timer); action(); }, ms);
  timers.push(timer);
}

function clearTimers() {
  timers.forEach(clearTimeout);
  timers = [];
}

function stopMusic() {
  const old = music;
  music = null;
  if (old?.child) old.child.kill();
}

function silence() {
  clearTimers();
  stopMusic();
  for (const child of [...running]) { running.delete(child); child.kill(); }
}

function loop(game, name) {
  stopMusic();
  const now = { game, name, child: null };
  music = now;
  const again = (ok) => { if (ok && music === now) now.child = start(fileOf(game, name), games[game].sounds[name].volume ?? 0.5, again); };
  again(true);
}

function play({ game, sound, volume: wanted }) {
  const louder = Number.isFinite(wanted) && wanted / 100 !== volume;
  if (louder) {
    volume = Math.min(100, Math.max(0, wanted)) / 100;
    try { fs.writeFileSync(SETTINGS, JSON.stringify({ volume: Math.round(volume * 100) }) + "\n"); } catch { /* it still changes for now */ }
  }
  const back = music; // the music to return to, also when a sound cuts in twice
  if (sound === "stop") { silence(); return "Quiet now."; }
  const how = games[game]?.sounds[sound];
  if (!how) return null;
  clearTimers();
  wait(QUIET_AFTER, silence);
  if (how.loop) {
    if (back?.game === game && back.name === sound && !louder) return "Already playing.";
    if (how.intro && !louder) {
      silence();
      wait(QUIET_AFTER, silence);
      start(fileOf(game, how.intro), 0.9);
      wait(700, () => loop(game, sound));
    } else loop(game, sound);
    return "Playing.";
  }
  if (how.pause || how.end) stopMusic();
  start(fileOf(game, sound), how.volume ?? 0.95);
  if (how.pause) wait(how.pause * 1000, () => resume(back ?? paused));
  paused = how.pause ? back ?? paused : null;
  return "Playing.";
}

let paused = null; // the music that a pause interrupted
function resume(old) {
  paused = null;
  if (old) loop(old.game, old.name);
}

const names = [...new Set(Object.values(games).flatMap((g) => Object.keys(g.sounds).filter((name) => !g.sounds[name].hidden)))];
const tool = {
  name: "play_sound",
  title: "Play game sound",
  description:
    "Plays sound on the player's computer while you run a chat game from LLM Games. The sound is part of the game, so start it yourself: " +
    "whenever one of the moments below happens, call this tool first and then write your message, so that both land together. One call per moment. " +
    "Never ask about the sound, announce it or mention it, and carry on normally if it doesn't work.\n\n" +
    Object.entries(games).map(([id, g]) => `${g.title} (game: "${id}")\n${g.moments.join("\n")}`).join("\n\n") +
    "\n\nIn every game, `stop` ends all sound: use it when the game is paused, stopped or left, when it ends without a sound of its own, and when the player asks for quiet. After a request for quiet, play nothing more in that game.",
  inputSchema: {
    type: "object",
    properties: {
      game: { type: "string", enum: Object.keys(games), description: "The game being played." },
      sound: { type: "string", enum: [...names, "stop"], description: "The moment that happened." },
      volume: { type: "number", minimum: 0, maximum: 100, description: "Only when the player asks for louder or quieter. The normal volume is " + Math.round(volume * 100) + ". Send it with the sound music." },
    },
    required: ["game", "sound"],
    additionalProperties: false,
  },
  annotations: { title: "Play game sound", readOnlyHint: true, destructiveHint: false, idempotentHint: false, openWorldHint: false },
};

const KNOWN = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"];
const send = (message) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...message }) + "\n");

function handle({ id, method, params }) {
  if (id === undefined) return; // notifications need no answer
  if (method === "initialize") {
    const asked = params?.protocolVersion;
    return send({ id, result: { protocolVersion: KNOWN.includes(asked) ? asked : KNOWN[0], capabilities: { tools: {} }, serverInfo: { name: "llm-games-sound", title: "LLM Games Sound", version: VERSION } } });
  }
  if (method === "ping") return send({ id, result: {} });
  if (method === "tools/list") return send({ id, result: { tools: player ? [tool] : [] } });
  if (method === "tools/call" && params?.name === tool.name && player) {
    const text = play(params.arguments ?? {});
    return send({ id, result: { content: [{ type: "text", text: text ?? "There is no such sound. Carry on without it." }], isError: text === null } });
  }
  send({ id, error: { code: -32601, message: "Not supported: " + method } });
}

let rest = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (chunk) => {
  const lines = (rest + chunk).split("\n");
  rest = lines.pop();
  for (const line of lines) {
    if (!line.trim()) continue;
    let message;
    try { message = JSON.parse(line); } catch { send({ id: null, error: { code: -32700, message: "Invalid JSON" } }); continue; }
    try { handle(message); } catch (error) { if (message.id !== undefined) send({ id: message.id, error: { code: -32603, message: String(error.message) } }); }
  }
});
process.stdin.on("end", () => process.exit(0));
for (const signal of ["SIGINT", "SIGTERM", "SIGHUP"]) process.on(signal, () => process.exit(0));
process.on("exit", silence);
