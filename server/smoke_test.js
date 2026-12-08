/** 로비·시작·상태 브로드캐스트 스모크 테스트 */
const { WebSocket } = require("ws");

const URL = process.env.HAMFIA_MP_URL || "ws://127.0.0.1:9080";

function once(ws, type, timeout = 3000) {
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error("timeout " + type)), timeout);
    const onMsg = (raw) => {
      const msg = JSON.parse(String(raw));
      if (msg.t === type) {
        clearTimeout(t);
        ws.off("message", onMsg);
        resolve(msg);
      }
    };
    ws.on("message", onMsg);
  });
}

async function client(nick) {
  const ws = new WebSocket(URL);
  await new Promise((res, rej) => {
    ws.once("open", res);
    ws.once("error", rej);
  });
  const welcome = await once(ws, "welcome");
  return { ws, id: welcome.id, nick };
}

(async () => {
  const a = await client("알파");
  const b = await client("베타");
  a.ws.send(JSON.stringify({ t: "create", nick: a.nick }));
  const room = await once(a.ws, "room");
  b.ws.send(JSON.stringify({ t: "join", code: room.code, nick: b.nick }));
  await once(b.ws, "room");
  a.ws.send(JSON.stringify({ t: "ready", on: true }));
  b.ws.send(JSON.stringify({ t: "ready", on: true }));
  const startA = await once(a.ws, "start");
  const startB = await once(b.ws, "start");
  if (startA.players.length !== 2 || startB.players.length !== 2) throw new Error("start players");
  a.ws.send(JSON.stringify({ t: "input", x: 1, y: 0 }));
  const state = await once(a.ws, "state");
  if (!state.players || state.players.length !== 2) throw new Error("state");
  console.log("SMOKE OK code=", room.code, "tick=", state.tick);
  a.ws.close();
  b.ws.close();
  process.exit(0);
})().catch((e) => {
  console.error("SMOKE FAIL", e);
  process.exit(1);
});
