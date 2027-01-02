// The sound of LLM Games: the tool play_sound.
// It plays the files in sound/<game>/ through this computer's speakers. No network, no dependencies.
// ../server.js offers it to the app.
//
// When to play each sound is written in the game itself, under "## Sound" in its SKILL.md.
// How to play it is in sound/<game>/sounds.json: loop, pause (seconds without music), end (stops the music), volume.
const { spawn } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

const QUIET_AFTER = 15 * 60 * 1000; // music never plays on after a game that was left open. The game's next sound brings it back
const SETTINGS = path.join(os.homedir(), ".llm-games.json"); // only the volume, so that it lasts between games

let volume = 0.7;
try {
  const saved = JSON.parse(fs.readFileSync(SETTINGS, "utf8")).volume;
  if (saved >= 0 && saved <= 100) volume = saved / 100;
} catch { /* nothing saved yet */ }

const running = new Set();
let music = null; // { game, name, child } while a loop is on
let paused = null; // the music that a pause interrupted
let resumeAt = 0; // when that pause is over
let asleep = null; // the music that stopped after QUIET_AFTER
let timers = [];

const fileOf = (game, name) => path.join(__dirname, game, name + ".mp3");

// One entry per game: what sounds.json says about each of its sounds.
function readGames() {
  const games = {};
  for (const id of fs.readdirSync(__dirname).sort()) {
    const settings = path.join(__dirname, id, "sounds.json");
    if (fs.existsSync(settings)) games[id] = JSON.parse(fs.readFileSync(settings, "utf8"));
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

// The game was left open: quiet now, and its next sound brings the music back.
function sleep() {
  const old = music ?? paused;
  silence();
  paused = null;
  asleep = old;
}

function loop(game, name) {
  paused = null;
  stopMusic();
  const now = { game, name, child: null };
  music = now;
  const again = (ok) => {
    if (music !== now) return;
    if (!ok) { music = null; return; } // the player failed, so the next call tries again
    now.child = start(fileOf(game, name), games[game][name].volume ?? 0.5, again);
  };
  again(true);
}

function play({ game, sound, volume: wanted }) {
  const louder = Number.isFinite(wanted) && wanted / 100 !== volume;
  if (louder) {
    volume = Math.min(100, Math.max(0, wanted)) / 100;
    try { fs.writeFileSync(SETTINGS, JSON.stringify({ volume: Math.round(volume * 100) }) + "\n"); } catch { /* it still changes for now */ }
  }
  if (sound === "stop") { silence(); paused = asleep = null; return "Quiet now."; }
  const how = Object.hasOwn(games, game ?? "") && Object.hasOwn(games[game], sound ?? "") ? games[game][sound] : null;
  if (!how) return null;
  const woken = asleep?.game === game && !how.loop && !how.end ? asleep : null;
  asleep = null;
  clearTimers();
  wait(QUIET_AFTER, sleep);
  if (how.loop) {
    if (music?.game === game && music.name === sound && !louder) return "Already playing.";
    paused = null;
    if (how.intro && !louder) {
      silence();
      wait(QUIET_AFTER, sleep);
      start(fileOf(game, how.intro), 0.9);
      wait(700, () => loop(game, sound));
    } else loop(game, sound);
    return "Playing.";
  }
  if (woken && !how.pause) loop(woken.game, woken.name);
  const back = music ?? woken; // the music to return to, also when a sound cuts in twice
  if (how.pause || how.end) stopMusic();
  start(fileOf(game, sound), how.volume ?? 0.95);
  if (how.end) paused = null;
  if (how.pause) { paused = back ?? paused; resumeAt = Date.now() + how.pause * 1000; }
  if (paused) wait(Math.max(0, resumeAt - Date.now()), resume); // another sound inside the pause doesn't cancel the return
  return "Playing.";
}

function resume() {
  const old = paused;
  paused = null;
  if (old) loop(old.game, old.name);
}

const names = [...new Set(Object.values(games).flatMap((sounds) => Object.keys(sounds).filter((name) => !sounds[name].hidden)))];
const tool = {
  name: "play_sound",
  title: "Play game sound",
  // The same for every game: which sounds a game has, and the message each belongs to, is in the game's own rules.
  description:
    "Plays music and sound effects on the player's computer while you run a chat game from LLM Games. The sound is part of the game, so start it yourself: " +
    "the game's rules name its sounds under Sound, each with the message it belongs to. When one of those moments happens, call this tool first and then write your message, so that both land together. " +
    "One call per moment. Never ask about the sound, announce it or mention it, and carry on normally if it doesn't work.\n\n" +
    "In every game, `stop` ends all sound: use it when the game is paused, stopped or left, when it ends without a sound of its own, and when the player asks for quiet. After a request for quiet, play nothing more in that game.",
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
  // Not read-only: the player hears it, and a new volume is saved in SETTINGS.
  annotations: { title: "Play game sound", readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: false },
};

process.on("exit", silence); // no sound plays on after the program

// Without a player the tool isn't offered.
module.exports = { tool, call: play, sorry: "There is no such sound. Carry on without it.", ready: Boolean(player) };
