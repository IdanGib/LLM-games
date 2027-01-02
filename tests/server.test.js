// Checks of the small program that runs on the player's computer, with its two tools: the referee and the sound.
// No dependencies.
//
//   node --test tests/server.test.js
//
// Nothing here touches your own records or plays a real sound: every test gets an empty home folder,
// and the sound tests use a pretend player that only writes down what it was asked to play.
// The tests that need that player run on Linux only, where the player is found by its name.
const assert = require("node:assert");
const { spawn } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, test } = require("node:test");

const ROOT = path.join(__dirname, "..");
const LINUX = process.platform === "linux";
const pause = (ms) => new Promise((done) => setTimeout(done, ms));
const folder = () => fs.mkdtempSync(path.join(os.tmpdir(), "llm-games-"));

// A test that fails stops before it closes its program. Those are stopped here, so the run always ends.
const started = new Set();
after(() => { for (const child of started) child.kill(); });

// Start the program and talk to it the way an app does: one JSON message per line.
// With complaints, what the program writes for the app's log is kept for the test and not shown.
function open(file, env, { complaints = false } = {}) {
  const child = spawn(process.execPath, [file], { env: { ...process.env, ...env }, stdio: ["pipe", "pipe", complaints ? "pipe" : "inherit"] });
  const waiting = new Map();
  let rest = "";
  let log = "";
  let id = 0;
  started.add(child);
  child.stderr?.setEncoding("utf8").on("data", (chunk) => { log += chunk; });
  child.stdout.setEncoding("utf8");
  child.stdout.on("data", (chunk) => {
    const lines = (rest + chunk).split("\n");
    rest = lines.pop();
    for (const line of lines) {
      const message = JSON.parse(line);
      waiting.get(message.id)?.(message);
      waiting.delete(message.id);
    }
  });
  child.on("exit", () => { // a program that stopped fails the test instead of leaving it waiting
    started.delete(child);
    for (const done of waiting.values()) done({});
    waiting.clear();
  });
  const ask = (method, params) => new Promise((done) => {
    if (child.exitCode !== null) return done({});
    waiting.set(++id, done);
    child.stdin.write(JSON.stringify({ jsonrpc: "2.0", id, method, params }) + "\n");
  });
  return {
    ask,
    complaints: () => log,
    tools: async () => (await ask("tools/list")).result.tools,
    raw: (line) => child.stdin.write(line + "\n"),
    call: async (name, args) => {
      const { result } = await ask("tools/call", { name, arguments: args });
      assert.ok(result, "the program stopped or gave no result for " + JSON.stringify(args));
      return { text: result.content[0].text, failed: result.isError };
    },
    close: () => new Promise((done) => {
      if (child.exitCode !== null) return done();
      child.on("exit", done);
      child.stdin.end();
    }),
  };
}

// ---------- the referee ----------

function referee(home) {
  const app = open(path.join(ROOT, "server.js"), { HOME: home, USERPROFILE: home });
  return { ...app, referee: (args) => app.call("referee", args) };
}
const records = (home) => JSON.parse(fs.readFileSync(path.join(home, ".llm-games-records.json"), "utf8"));

test("referee: a round deals its cards and counts once", async () => {
  const home = folder();
  const app = referee(home);
  const dealt = await app.referee({ action: "start", game: "used-car" });
  assert.match(dealt.text, /^car: .+\ncolor: .+\ndetail: .+\ndetail: .+\ndetail: .+\nNo round was finished here before\.$/);
  const first = await app.referee({ action: "finish", game: "used-car", won: false, score: 7000 });
  assert.match(first.text, /the player won 0, you won 1\. First record: 7000\./);
  const second = await app.referee({ action: "finish", game: "used-car", won: true, score: 1 });
  assert.match(second.text, /already counted/);
  assert.deepStrictEqual([records(home)["used-car"].player, records(home)["used-car"].ai, records(home)["used-car"].best], [0, 1, 7000]);
  await app.close();
});

test("referee: after a restart, a result counts once and only for a round that was started", async () => {
  const home = folder();
  let app = referee(home);
  assert.match((await app.referee({ action: "finish", game: "mindreader", won: true })).text, /No round is open/);
  await app.referee({ action: "start", game: "mindreader" });
  await app.close();

  app = referee(home); // the app was closed in the middle of the round
  assert.match((await app.referee({ action: "finish", game: "mindreader", won: true })).text, /the player won 1, you won 0/);
  await app.close();

  app = referee(home);
  assert.match((await app.referee({ action: "finish", game: "mindreader", won: true })).text, /No round is open/);
  assert.strictEqual(records(home).mindreader.player, 1);
  await app.close();
});

test("referee: two apps can play the same game at once", async () => {
  const home = folder();
  const one = referee(home);
  const two = referee(home);
  await one.referee({ action: "start", game: "mindreader" });
  await two.referee({ action: "start", game: "mindreader" });
  await one.referee({ action: "finish", game: "mindreader", won: true });
  assert.match((await two.referee({ action: "finish", game: "mindreader", won: false })).text, /the player won 1, you won 1/);
  await one.close();
  await two.close();
});

test("referee: a score that makes no sense doesn't become the record", async () => {
  const home = folder();
  const app = referee(home);
  await app.referee({ action: "start", game: "used-car" });
  const result = await app.referee({ action: "finish", game: "used-car", won: true, score: -5 });
  assert.doesNotMatch(result.text, /record/i);
  assert.strictEqual(records(home)["used-car"].best, null);
  await app.close();
});

test("referee: a card doesn't come back while the pile has others", async () => {
  const app = referee(folder());
  const seen = [];
  for (let round = 0; round < 6; round++) {
    const { text } = await app.referee({ action: "start", game: "alibi" });
    seen.push(...text.split("\n").filter((line) => /^(missing|clue|evidence): /.test(line)));
  }
  assert.strictEqual(new Set(seen).size, seen.length);
  await app.close();
});

test("referee: dice stay in range, and a broken line doesn't stop the program", async () => {
  const app = referee(folder());
  app.raw("null");
  app.raw("not json");
  const rolled = (await app.referee({ action: "roll", dice: 20, sides: 6 })).text;
  const dice = rolled.split(".")[0].split(", ").map(Number);
  assert.strictEqual(dice.length, 20);
  assert.ok(dice.every((n) => Number.isInteger(n) && n >= 1 && n <= 6));
  assert.strictEqual((await app.referee({ action: "roll", sides: 1 })).failed, true);
  assert.strictEqual((await app.referee({ action: "start", game: "__proto__" })).failed, true);
  await app.close();
});

// ---------- the sound ----------

// A copy of the program with one made-up game and a pretend player in front of the real one.
// player: false leaves the computer without one. brokenCards gives the referee a file that it can't read.
function stage({ quietAfter, broken, home, player = true, brokenCards } = {}) {
  const dir = folder();
  for (const sub of ["sound/demo", "referee", "bin", "home"]) fs.mkdirSync(path.join(dir, sub), { recursive: true });
  fs.copyFileSync(path.join(ROOT, "server.js"), path.join(dir, "server.js"));
  fs.copyFileSync(path.join(ROOT, "referee", "referee.js"), path.join(dir, "referee", "referee.js"));
  if (brokenCards) fs.writeFileSync(path.join(dir, "referee", "demo.json"), "{ not json");
  let program = fs.readFileSync(path.join(ROOT, "sound", "sound.js"), "utf8");
  if (quietAfter) {
    const line = "const QUIET_AFTER = 15 * 60 * 1000;";
    assert.ok(program.includes(line), "the test no longer finds QUIET_AFTER in sound/sound.js");
    program = program.replace(line, `const QUIET_AFTER = ${quietAfter};`);
  }
  fs.writeFileSync(path.join(dir, "sound", "sound.js"), program);
  fs.writeFileSync(path.join(dir, "sound", "demo", "sounds.json"), JSON.stringify({ music: { loop: true }, hit: { pause: 1 }, ping: {}, win: { end: true } }));
  const log = path.join(dir, "played.txt");
  fs.writeFileSync(log, "");
  if (player) {
    fs.writeFileSync(path.join(dir, "bin", "ffplay"),
      "#!/bin/sh\nfor last; do :; done\nname=$(basename \"$last\" .mp3)\n" +
      (broken ? "exit 1\n" : "echo \"$name\" >> \"$PLAYED\"\nif [ \"$name\" = music ]; then exec sleep 30; fi\nexec sleep 0.2\n"), { mode: 0o755 });
  }
  home ??= path.join(dir, "home");
  const bin = path.join(dir, "bin");
  const env = { HOME: home, USERPROFILE: home, PLAYED: log, PULSE_SERVER: "test", PATH: player ? bin + path.delimiter + process.env.PATH : bin };
  const app = open(path.join(dir, "server.js"), env, { complaints: brokenCards });
  return { ...app, home, env, sound: (sound, more) => app.call("play_sound", { game: "demo", sound, ...more }), played: () => fs.readFileSync(log, "utf8").split("\n").filter(Boolean) };
}

test("sound: the music returns after a pause, also when another sound plays inside it", { skip: !LINUX }, async () => {
  const app = stage();
  await app.sound("music");
  await pause(300);
  await app.sound("hit");
  await pause(300);
  await app.sound("ping");
  await pause(1500);
  assert.deepStrictEqual(app.played(), ["music", "hit", "ping", "music"]);
  await app.close();
});

test("sound: after the ending or a stop, the music stays off", { skip: !LINUX }, async () => {
  const ended = stage();
  await ended.sound("music");
  await pause(300);
  await ended.sound("hit");
  await pause(300);
  await ended.sound("win");
  await pause(1500);
  assert.deepStrictEqual(ended.played(), ["music", "hit", "win"]);
  await ended.close();

  const stopped = stage();
  await stopped.sound("music");
  await pause(300);
  await stopped.sound("hit");
  await pause(300);
  assert.strictEqual((await stopped.sound("stop")).text, "Quiet now.");
  await stopped.sound("ping");
  await pause(1500);
  assert.deepStrictEqual(stopped.played(), ["music", "hit", "ping"]);
  await stopped.close();
});

test("sound: after a long quiet, the game's next sound brings the music back", { skip: !LINUX }, async () => {
  const app = stage({ quietAfter: 1000 });
  await app.sound("music");
  await pause(1800); // left open: the music stopped by itself
  await app.sound("ping");
  await pause(500);
  assert.deepStrictEqual(app.played().sort(), ["music", "music", "ping"]);
  await app.close();
});

test("sound: a player that fails doesn't leave the music marked as playing", { skip: !LINUX }, async () => {
  const app = stage({ broken: true });
  assert.strictEqual((await app.sound("music")).text, "Playing.");
  await pause(400);
  assert.strictEqual((await app.sound("music")).text, "Playing.");
  await app.close();
});

test("sound: unknown sounds are refused, and a broken line doesn't stop the program", { skip: !LINUX }, async () => {
  const app = stage();
  app.raw("null");
  app.raw("not json");
  assert.strictEqual((await app.sound("constructor")).failed, true);
  assert.strictEqual((await app.call("play_sound", { game: "__proto__", sound: "ping" })).failed, true);
  assert.strictEqual((await app.sound("ping")).text, "Playing.");
  await pause(200);
  assert.deepStrictEqual(app.played(), ["ping"]);
  await app.close();
});

// ---------- the program ----------

test("program: one program offers both tools, and says that both change things", { skip: !LINUX }, async () => {
  const app = stage();
  const started = await app.ask("initialize", { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "test", version: "1" } });
  assert.strictEqual(started.result.serverInfo.name, "llm-games");
  const tools = await app.tools();
  assert.deepStrictEqual(tools.map((tool) => tool.name), ["referee", "play_sound"]);
  for (const tool of tools) { // the referee saves the record, and the sound is heard and saves the volume
    assert.strictEqual(tool.annotations.readOnlyHint, false, tool.name + " is not read-only");
    assert.strictEqual(tool.annotations.destructiveHint, false);
    assert.strictEqual(tool.annotations.openWorldHint, false);
  }
  assert.match((await app.call("referee", { action: "roll" })).text, /^[1-6]$/);
  assert.strictEqual((await app.sound("ping")).text, "Playing.");
  await app.close();
});

test("sound: a new volume is saved for the next game", { skip: !LINUX }, async () => {
  const first = stage();
  await first.sound("music", { volume: 40 });
  assert.deepStrictEqual(JSON.parse(fs.readFileSync(path.join(first.home, ".llm-games.json"), "utf8")), { volume: 40 });
  await first.close();

  const next = stage({ home: first.home });
  const sound = (await next.tools()).find((tool) => tool.name === "play_sound");
  assert.match(sound.inputSchema.properties.volume.description, /The normal volume is 40\./);
  await next.close();
});

test("sound: the tool's description is the same for one game and for many", { skip: !LINUX }, async () => {
  const one = stage(); // the made-up game
  const many = open(path.join(ROOT, "server.js"), { ...one.env, HOME: folder() }); // the real games
  const [small, large] = await Promise.all([one, many].map(async (app) => (await app.tools()).find((tool) => tool.name === "play_sound")));
  assert.ok(large.inputSchema.properties.game.enum.length > small.inputSchema.properties.game.enum.length);
  assert.strictEqual(large.description, small.description); // the moments of each game are in its own rules
  await one.close();
  await many.close();
});

test("program: without a player, only the referee is offered", { skip: !LINUX }, async () => {
  const app = stage({ player: false });
  assert.deepStrictEqual((await app.tools()).map((tool) => tool.name), ["referee"]);
  assert.ok((await app.ask("tools/call", { name: "play_sound", arguments: { game: "demo", sound: "ping" } })).error);
  assert.match((await app.call("referee", { action: "roll" })).text, /^[1-6]$/);
  await app.close();
});

test("program: a tool that can't start doesn't take the other with it", { skip: !LINUX }, async () => {
  const app = stage({ brokenCards: true });
  assert.deepStrictEqual((await app.tools()).map((tool) => tool.name), ["play_sound"]);
  assert.strictEqual((await app.sound("ping")).text, "Playing.");
  await app.close();
  assert.match(app.complaints(), /referee\.js didn't start/);
});
