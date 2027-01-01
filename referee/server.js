// The referee of LLM Games: a small local MCP server with one tool, referee.
// It does what an AI can't do by itself: deal random cards, roll fair dice and remember the record after the chat ends.
// No network, no dependencies.
//
// referee/<game>.json holds the cards of a game. When to call the tool is written in the game itself, under "## Referee".
const { randomInt } = require("node:crypto");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

const VERSION = "1.0.1";
const RECORDS = path.join(os.homedir(), ".llm-games-records.json"); // wins, best scores and the cards already used

const games = {};
for (const file of fs.readdirSync(__dirname).sort()) {
  if (file.endsWith(".json")) games[file.slice(0, -5)] = JSON.parse(fs.readFileSync(path.join(__dirname, file), "utf8"));
}

const count = (value) => (Number.isInteger(value) && value > 0 ? value : 0);

// Read again on every call, because another app on this computer may be playing too.
function readRecords() {
  try {
    const saved = JSON.parse(fs.readFileSync(RECORDS, "utf8"));
    return saved && typeof saved === "object" && !Array.isArray(saved) ? saved : {};
  } catch { return {}; }
}

function recordOf(all, game) {
  const old = all[game] ?? {};
  return { player: count(old.player), ai: count(old.ai), best: Number.isFinite(old.best) ? old.best : null, open: old.open === true, used: old.used && typeof old.used === "object" ? old.used : {} };
}

function save(all) {
  try {
    const draft = RECORDS + "." + process.pid;
    fs.writeFileSync(draft, JSON.stringify(all, null, 2) + "\n");
    fs.renameSync(draft, RECORDS);
  } catch { /* the game goes on, only without a record */ }
}

const tally = (r) => `All time: the player won ${r.player}, you won ${r.ai}.`;

// Cards don't come back until the whole pile was used, also in a new chat.
function deal(name, { from, deal: wanted = 1 }, used) {
  const before = Array.isArray(used[name]) ? used[name] : [];
  let left = from.filter((card) => !before.includes(card));
  const fresh = left.length < wanted;
  if (fresh) left = [...from];
  const dealt = [];
  while (dealt.length < wanted) dealt.push(left.splice(randomInt(left.length), 1)[0]);
  used[name] = fresh ? dealt : [...before, ...dealt];
  return dealt;
}

let counted = {}; // the rounds that this program started: true once the round has a result

function start(game) {
  const all = readRecords();
  const record = recordOf(all, game);
  const { cards = {}, secret, best } = games[game];
  const lines = [];
  for (const [name, pile] of Object.entries(cards)) {
    for (const card of deal(name, pile, record.used)) lines.push(`${name}: ${secret ? Buffer.from(card).toString("base64") : card}`);
  }
  record.open = true; // saved, so that a result also counts after this program was restarted
  all[game] = record;
  save(all);
  counted[game] = false;
  lines.push(record.player + record.ai ? tally(record) : "No round was finished here before.");
  if (best && record.best !== null) lines.push(`Record to beat: ${record.best}.`);
  return lines.join("\n");
}

function finish(game, won, score) {
  if (typeof won !== "boolean") return null;
  const all = readRecords();
  const record = recordOf(all, game);
  if (counted[game]) return "This round was already counted. " + tally(record);
  if (counted[game] === undefined && !record.open) return "No round is open, so nothing was counted. " + tally(record);
  record.open = false;
  record[won ? "player" : "ai"] += 1;
  const { best } = games[game];
  let news = "";
  if (best && Number.isFinite(score) && score >= 0 && score <= 1e9) {
    const old = record.best;
    const better = old === null || (best === "lowest" ? score < old : score > old);
    if (better) record.best = score;
    news = old === null ? ` First record: ${score}.` : better ? ` New record: ${score}. It was ${old}.` : ` The record stays ${old}.`;
  }
  all[game] = record;
  save(all);
  counted[game] = true;
  return tally(record) + news;
}

function roll(dice = 1, sides = 6) {
  if (!(count(dice) && dice <= 20 && count(sides) && sides >= 2 && sides <= 1000)) return null;
  const rolled = Array.from({ length: dice }, () => randomInt(sides) + 1);
  return dice === 1 ? String(rolled[0]) : `${rolled.join(", ")}. Total: ${rolled.reduce((a, b) => a + b)}.`;
}

function call({ action, game, won, score, dice, sides } = {}) {
  if (action === "roll") return roll(dice, sides);
  if (!Object.hasOwn(games, game ?? "")) return null;
  if (action === "start") return start(game);
  if (action === "finish") return finish(game, won, score);
  return null;
}

const tool = {
  name: "referee",
  title: "Game referee",
  description:
    "The referee of LLM Games. It deals random cards, rolls fair dice and keeps the record, which you can't do yourself. " +
    "Use it only while you run one of these games, at the moments the game's rules name. Call it yourself, right before the message it belongs to. " +
    "Never ask about it, announce it or mention it, and carry on normally if it doesn't work.\n\n" +
    "- `start`: a new round begins. Gives the cards and the record.\n" +
    "- `finish`: the round has a result. Say in `won` whether the player won.\n" +
    "- `roll`: the rules call for luck. Use the numbers exactly as they come.",
  inputSchema: {
    type: "object",
    properties: {
      action: { type: "string", enum: ["start", "finish", "roll"], description: "What the referee should do." },
      game: { type: "string", enum: Object.keys(games), description: "The game being played. Needed for start and finish." },
      won: { type: "boolean", description: "For finish: true if the player won, false if you did." },
      score: { type: "number", minimum: 0, description: "For finish, in games that keep a best score: the player's result as a plain number." },
      dice: { type: "integer", minimum: 1, maximum: 20, description: "For roll: how many dice. Normally 1." },
      sides: { type: "integer", minimum: 2, maximum: 1000, description: "For roll: sides per die. Normally 6." },
    },
    required: ["action"],
    additionalProperties: false,
  },
  annotations: { title: "Game referee", readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: false },
};

const KNOWN = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"];
const send = (message) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...message }) + "\n");

function handle({ id, method, params }) {
  if (id === undefined) return; // notifications need no answer
  if (method === "initialize") {
    const asked = params?.protocolVersion;
    return send({ id, result: { protocolVersion: KNOWN.includes(asked) ? asked : KNOWN[0], capabilities: { tools: {} }, serverInfo: { name: "llm-games-referee", title: "LLM Games Referee", version: VERSION } } });
  }
  if (method === "ping") return send({ id, result: {} });
  if (method === "tools/list") return send({ id, result: { tools: [tool] } });
  if (method === "tools/call" && params?.name === tool.name) {
    const text = call(params.arguments ?? {});
    return send({ id, result: { content: [{ type: "text", text: text ?? "The referee can't do that. Carry on without it." }], isError: text === null } });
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
    try { handle(message); } catch (error) { if (message?.id !== undefined) send({ id: message.id, error: { code: -32603, message: String(error.message) } }); }
  }
});
process.stdin.on("end", () => process.exit(0));
