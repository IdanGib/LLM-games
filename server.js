// LLM Games on the player's computer: one small local MCP server with two tools, referee and play_sound.
// This file only talks to the app. What the tools do is in referee/referee.js and sound/sound.js.
// No network, no dependencies.
const VERSION = "2.0.0";

// Each tool starts by itself, so one that can't start doesn't take the other with it.
const tools = [];
for (const file of ["./referee/referee.js", "./sound/sound.js"]) {
  try {
    const found = require(file);
    if (found.ready !== false) tools.push(found);
  } catch (error) {
    process.stderr.write(`llm-games: ${file} didn't start, so the games run without it: ${error.message}\n`);
  }
}

const KNOWN = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"];
const send = (message) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...message }) + "\n");

function handle({ id, method, params }) {
  if (id === undefined) return; // notifications need no answer
  if (method === "initialize") {
    const asked = params?.protocolVersion;
    return send({ id, result: { protocolVersion: KNOWN.includes(asked) ? asked : KNOWN[0], capabilities: { tools: {} }, serverInfo: { name: "llm-games", title: "LLM Games", version: VERSION } } });
  }
  if (method === "ping") return send({ id, result: {} });
  if (method === "tools/list") return send({ id, result: { tools: tools.map((found) => found.tool) } });
  const found = method === "tools/call" && tools.find((one) => one.tool.name === params?.name);
  if (found) {
    const text = found.call(params.arguments ?? {});
    return send({ id, result: { content: [{ type: "text", text: text ?? found.sorry }], isError: text === null } });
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
for (const signal of ["SIGINT", "SIGTERM", "SIGHUP"]) process.on(signal, () => process.exit(0)); // the sound stops with the program
