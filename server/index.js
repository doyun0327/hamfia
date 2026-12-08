/**
 * HAMFIA 2인 협동 WebSocket 서버 (메모리 기반 방/세션)
 * 실행: npm start  (기본 ws://127.0.0.1:9080)
 *
 * 프로토콜은 JSON 한 메시지씩.
 * 현재 단계: 로비 + 집 맵에서 이동 동기화만 (미션/협동 규칙 없음)
 */
const http = require("http");
const fs = require("fs");
const path = require("path");
const { WebSocketServer } = require("ws");

const PORT = Number(process.env.HAMFIA_MP_PORT || 9080);
const PUBLIC_BASE = process.env.HAMFIA_PUBLIC_BASE || `http://127.0.0.1:${PORT}`;
const TICK_HZ = 20;
const MAX_PLAYERS = 2;
const SPEED = 88; // tuning.leader_speed 와 맞춤
const SPEED_SLACK = 1.35;
const CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";

const mapPath = path.join(__dirname, "..", "assets", "maps", "human_house", "map.json");
const map = JSON.parse(fs.readFileSync(mapPath, "utf8"));
const TILE = map.tile_size || 32;
const MAP_W = map.width * TILE;
const MAP_H = map.height * TILE;
const COLL = map.collision_tiles;
const SPAWNS = [
  { x: 160, y: 1040, look: "leader" },
  { x: 208, y: 1040, look: "golden" },
];

/** @type {Map<string, Room>} */
const rooms = new Map();
/** @type {Map<import('ws').WebSocket, Player>} */
const sockets = new Map();

let nextPlayerSeq = 1;

function uid(prefix) {
  return `${prefix}_${nextPlayerSeq++}_${Math.random().toString(36).slice(2, 7)}`;
}

function makeCode() {
  let code = "";
  for (let i = 0; i < 4; i++) code += CODE_ALPHABET[(Math.random() * CODE_ALPHABET.length) | 0];
  if (rooms.has(code)) return makeCode();
  return code;
}

function solidAt(x, y) {
  const tx = Math.floor(x / TILE);
  const ty = Math.floor(y / TILE);
  if (ty < 0 || tx < 0 || ty >= COLL.length || tx >= COLL[0].length) return true;
  return Number(COLL[ty][tx]) === 1;
}

function resolveMove(px, py, dx, dy, dt) {
  const len = Math.hypot(dx, dy);
  let nx = dx;
  let ny = dy;
  if (len > 1) {
    nx /= len;
    ny /= len;
  }
  const step = SPEED * dt;
  let x = px;
  let y = py;
  const tryX = x + nx * step;
  if (!solidAt(tryX, y)) x = tryX;
  const tryY = y + ny * step;
  if (!solidAt(x, tryY)) y = tryY;
  x = Math.max(8, Math.min(MAP_W - 8, x));
  y = Math.max(8, Math.min(MAP_H - 8, y));
  return { x, y, moving: Math.hypot(nx, ny) > 0.05 && (x !== px || y !== py), facing: facingOf(nx, ny) };
}

function facingOf(nx, ny) {
  if (Math.hypot(nx, ny) < 0.05) return null;
  if (Math.abs(nx) > Math.abs(ny) * 1.15) return nx > 0 ? "right" : "left";
  return ny > 0 ? "down" : "up";
}

class Player {
  constructor(ws, nick) {
    this.id = uid("p");
    this.ws = ws;
    this.nick = (nick || "햄찌").slice(0, 12);
    this.ready = false;
    this.room = null;
    this.x = SPAWNS[0].x;
    this.y = SPAWNS[0].y;
    this.facing = "down";
    this.moving = false;
    this.look = "leader";
    this.inputX = 0;
    this.inputY = 0;
    this.lastInputAt = 0;
  }

  send(obj) {
    if (this.ws.readyState === 1) this.ws.send(JSON.stringify(obj));
  }
}

class Room {
  constructor(host) {
    this.code = makeCode();
    this.players = [];
    this.phase = "lobby"; // lobby | play
    this.tick = 0;
    this.createdAt = Date.now();
    this.add(host);
  }

  add(p) {
    if (this.players.length >= MAX_PLAYERS) return false;
    const slot = this.players.length;
    p.room = this;
    p.ready = false;
    p.look = SPAWNS[slot].look;
    p.x = SPAWNS[slot].x;
    p.y = SPAWNS[slot].y;
    p.facing = "down";
    p.moving = false;
    p.inputX = 0;
    p.inputY = 0;
    this.players.push(p);
    return true;
  }

  remove(p) {
    this.players = this.players.filter((x) => x !== p);
    p.room = null;
    p.ready = false;
    if (this.players.length === 0) {
      rooms.delete(this.code);
      return;
    }
    if (this.phase === "play") {
      this.broadcast({ t: "peer_left", id: p.id, nick: p.nick });
      // 1명만 남으면 로비로 되돌리지 않고 계속 탐(혼자 돌아다니기 가능)
    }
    this.broadcastLobby();
  }

  lobbyPayload() {
    return {
      t: "lobby",
      code: this.code,
      link: `${PUBLIC_BASE}/?room=${this.code}`,
      phase: this.phase,
      max: MAX_PLAYERS,
      players: this.players.map((p) => ({
        id: p.id,
        nick: p.nick,
        ready: p.ready,
        look: p.look,
      })),
    };
  }

  broadcastLobby() {
    this.broadcast(this.lobbyPayload());
  }

  broadcast(obj) {
    const raw = JSON.stringify(obj);
    for (const p of this.players) {
      if (p.ws.readyState === 1) p.ws.send(raw);
    }
  }

  tryStart() {
    if (this.phase !== "lobby") return;
    if (this.players.length < 1) return;
    if (this.players.length < MAX_PLAYERS) return; // 2명 모일 때까지 대기
    if (!this.players.every((p) => p.ready)) return;
    this.phase = "play";
    this.tick = 0;
    this.players.forEach((p, i) => {
      p.x = SPAWNS[i].x;
      p.y = SPAWNS[i].y;
      p.facing = "down";
      p.moving = false;
      p.inputX = 0;
      p.inputY = 0;
      p.look = SPAWNS[i].look;
    });
    this.broadcast({
      t: "start",
      code: this.code,
      tick: this.tick,
      map: "human_house",
      players: this.players.map((p) => ({
        id: p.id,
        nick: p.nick,
        x: p.x,
        y: p.y,
        facing: p.facing,
        look: p.look,
      })),
    });
  }

  step(dt) {
    if (this.phase !== "play") return;
    this.tick += 1;
    for (const p of this.players) {
      // 입력이 끊기면 정지
      if (Date.now() - p.lastInputAt > 400) {
        p.inputX = 0;
        p.inputY = 0;
      }
      const before = { x: p.x, y: p.y };
      const moved = resolveMove(p.x, p.y, p.inputX, p.inputY, dt);
      // 속도 검증 (과도한 순간이동 차단)
      const dist = Math.hypot(moved.x - before.x, moved.y - before.y);
      const maxDist = SPEED * SPEED_SLACK * dt;
      if (dist > maxDist && maxDist > 0) {
        const k = maxDist / dist;
        moved.x = before.x + (moved.x - before.x) * k;
        moved.y = before.y + (moved.y - before.y) * k;
      }
      p.x = moved.x;
      p.y = moved.y;
      p.moving = moved.moving;
      if (moved.facing) p.facing = moved.facing;
    }
    this.broadcast({
      t: "state",
      tick: this.tick,
      players: this.players.map((p) => ({
        id: p.id,
        x: Math.round(p.x * 10) / 10,
        y: Math.round(p.y * 10) / 10,
        facing: p.facing,
        moving: p.moving,
      })),
    });
  }
}

function send(ws, obj) {
  if (ws.readyState === 1) ws.send(JSON.stringify(obj));
}

function onMessage(ws, data) {
  let msg;
  try {
    msg = JSON.parse(String(data));
  } catch {
    return send(ws, { t: "error", msg: "잘못된 메시지" });
  }
  const p = sockets.get(ws);
  if (!p) return;

  switch (msg.t) {
    case "create": {
      if (p.room) p.room.remove(p);
      p.nick = String(msg.nick || p.nick).slice(0, 12) || "햄찌";
      const room = new Room(p);
      rooms.set(room.code, room);
      p.send({ t: "room", code: room.code, link: `${PUBLIC_BASE}/?room=${room.code}`, you: p.id });
      room.broadcastLobby();
      break;
    }
    case "join": {
      const code = String(msg.code || "").trim().toUpperCase();
      const room = rooms.get(code);
      if (!room) return p.send({ t: "error", msg: "방을 찾을 수 없어요" });
      if (room.phase !== "lobby") return p.send({ t: "error", msg: "이미 시작한 방이에요" });
      if (room.players.length >= MAX_PLAYERS) return p.send({ t: "error", msg: "방이 가득 찼어요 (최대 2명)" });
      if (p.room) p.room.remove(p);
      p.nick = String(msg.nick || p.nick).slice(0, 12) || "햄찌";
      if (!room.add(p)) return p.send({ t: "error", msg: "입장에 실패했어요" });
      p.send({ t: "room", code: room.code, link: `${PUBLIC_BASE}/?room=${room.code}`, you: p.id });
      room.broadcastLobby();
      break;
    }
    case "ready": {
      if (!p.room || p.room.phase !== "lobby") return;
      p.ready = !!msg.on;
      p.room.broadcastLobby();
      p.room.tryStart();
      break;
    }
    case "input": {
      if (!p.room || p.room.phase !== "play") return;
      let x = Number(msg.x) || 0;
      let y = Number(msg.y) || 0;
      const len = Math.hypot(x, y);
      if (len > 1) {
        x /= len;
        y /= len;
      }
      p.inputX = x;
      p.inputY = y;
      p.lastInputAt = Date.now();
      break;
    }
    case "leave": {
      if (p.room) p.room.remove(p);
      p.send({ t: "left" });
      break;
    }
    case "ping": {
      p.send({ t: "pong", t0: msg.t0 || 0 });
      break;
    }
    default:
      p.send({ t: "error", msg: `알 수 없는 메시지: ${msg.t}` });
  }
}

const server = http.createServer((req, res) => {
  if (req.url === "/health") {
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ ok: true, rooms: rooms.size, players: sockets.size }));
    return;
  }
  // 간단한 초대 안내 페이지 (웹 클라이언트가 따로 있을 때 ?room= 전달용)
  if ((req.url || "").startsWith("/")) {
    const u = new URL(req.url, PUBLIC_BASE);
    const room = u.searchParams.get("room");
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    res.end(`<!doctype html><meta charset=utf-8><title>HAMFIA 초대</title>
<body style="font-family:sans-serif;background:#2a1c17;color:#fbf3e6;padding:40px">
<h1>햄찌 도적단</h1>
<p>${room ? `초대 코드: <b style="font-size:28px">${room}</b>` : "멀티플레이 서버가 실행 중이에요."}</p>
<p>게임 클라이언트에서 "친구와 출동하기" → 코드 입장으로 들어와 주세요.</p>
<p>서버: ws://&lt;이 컴퓨터&gt;:${PORT}</p>
</body>`);
    return;
  }
  res.writeHead(404);
  res.end();
});

const wss = new WebSocketServer({ server });

wss.on("connection", (ws) => {
  const p = new Player(ws, "햄찌");
  sockets.set(ws, p);
  p.send({ t: "welcome", id: p.id, server: "hamfia-mp", max: MAX_PLAYERS });

  ws.on("message", (data) => onMessage(ws, data));
  ws.on("close", () => {
    if (p.room) p.room.remove(p);
    sockets.delete(ws);
  });
  ws.on("error", () => {
    if (p.room) p.room.remove(p);
    sockets.delete(ws);
  });
});

setInterval(() => {
  const dt = 1 / TICK_HZ;
  for (const room of rooms.values()) room.step(dt);
}, 1000 / TICK_HZ);

// 빈 로비 방 청소 (30분)
setInterval(() => {
  const now = Date.now();
  for (const [code, room] of rooms) {
    if (room.players.length === 0) rooms.delete(code);
    else if (room.phase === "lobby" && now - room.createdAt > 30 * 60 * 1000 && room.players.every((p) => p.ws.readyState !== 1)) {
      rooms.delete(code);
    }
  }
}, 60_000);

server.listen(PORT, () => {
  console.log(`[hamfia-mp] listening on ws://127.0.0.1:${PORT}`);
  console.log(`[hamfia-mp] invite base ${PUBLIC_BASE}`);
});
