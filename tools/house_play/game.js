// HAMFIA 인간의 집 — 햄스터 이동 · 애니메이션 · 카메라 · 충돌 (PC 웹, 방향키 전용)
// 맵 데이터는 assets/chapter2_house/map/map.json (레이어·충돌)
// 캐릭터는 대장 햄찌(assets/common/hamster/mcp/hamster_leader_32.png)를 4방향으로 늘린 assets/common/hamster/walk/leader_4dir.png
(() => {
  "use strict";
  const ROOT = "../../";
  const MAP_DIR = ROOT + "assets/chapter2_house/map/";
  const HAMSTER_SHEET = ROOT + "assets/common/hamster/walk/leader_4dir.png";

  // ---- 튜닝 값 ----
  const SPEED = 84;                 // px/s (맵 픽셀 기준, 약 2.6타일/초)
  const FOOT_W = 16, FOOT_H = 8;    // 발밑 충돌 상자 (발 기준점이 상자 아래 가운데)
  const CELL = 32, ANCHOR_X = 16, ANCHOR_Y = 31;  // 시트 칸 안의 발 기준점
  const DIR_ROW = { down: 0, up: 1, left: 2, right: 3 };
  const WALK_FPS = 10;
  // 정지 애니메이션: [idle 프레임(0 기본,1 킁킁,2 귀,3 깜빡), 초]
  const IDLE_SEQ = [[0, 1.3], [1, .1], [0, .1], [1, .1], [0, .1], [1, .1], [0, 1.0],
                    [2, .16], [0, .12], [2, .16], [0, 1.1], [3, .12], [0, .7], [1, .1], [0, .1], [1, .1], [0, .9]];
  const CAM_FOLLOW = 6.5;           // 카메라 따라붙는 빠르기 (클수록 빠름)
  const LOOK_AHEAD = 22;            // 이동 방향으로 조금 앞을 보여줌 (px)
  const VIEW_TILES_W = 18, VIEW_TILES_H = 11;  // 대략 이 정도 타일이 보이도록 정수 배율 선택

  const KEY_DIR = { ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right" };

  const canvas = document.getElementById("game");
  const ctx = canvas.getContext("2d");
  let map, sheet, staticLayer, sprites = {};
  let solidTiles, objectRects = [], drawObjects = [];
  let zoom = 3, viewW = 0, viewH = 0;

  const ham = { x: 0, y: 0, facing: "down", moving: false, walkT: 0, idleT: 0, vx: 0, vy: 0 };
  const cam = { x: 0, y: 0 };
  const held = [];                  // 눌린 방향키 (누른 순서)
  const debug = { collision: false };

  const loadImg = src => new Promise((ok, fail) => {
    const im = new Image(); im.onload = () => ok(im); im.onerror = () => fail(new Error("load " + src)); im.src = src;
  });

  // ---------------------------------------------------------------- 초기화
  async function init() {
    map = await (await fetch(MAP_DIR + "map.json")).json();
    const T = map.tile_size;
    const [tileset, shadows] = await Promise.all([loadImg(MAP_DIR + map.tileset.image), loadImg(MAP_DIR + map.shadows)]);
    sheet = await loadImg(HAMSTER_SHEET);
    await Promise.all([...new Set(map.objects.map(o => o.sprite))].map(async s => sprites[s] = await loadImg(MAP_DIR + s)));

    // 움직이지 않는 레이어는 한 번만 그려 둔다: 바닥 → 벽 → 벽 장식 → 깔개 → 그림자
    staticLayer = document.createElement("canvas");
    staticLayer.width = map.width * T; staticLayer.height = map.height * T;
    const sc = staticLayer.getContext("2d");
    sc.imageSmoothingEnabled = false;
    const cols = map.tileset.columns;
    for (const name of ["floor", "walls"]) {
      map.layers[name].forEach((row, y) => row.forEach((id, x) => {
        if (id >= 0) sc.drawImage(tileset, (id % cols) * T, Math.floor(id / cols) * T, T, T, x * T, y * T, T, T);
      }));
    }
    for (const layer of ["wall_decor", "rugs"]) for (const o of map.objects) if (o.layer === layer) sc.drawImage(sprites[o.sprite], o.x, o.y);
    sc.drawImage(shadows, 0, 0);

    // 충돌: 벽 타일 격자 + 가구 발밑 상자
    solidTiles = map.collision_tiles;
    objectRects = map.objects.flatMap(o => o.collision.map(([x, y, w, h]) => ({ x, y, w, h, id: o.id })));
    // 발밑 y 로 정렬해서 그릴 물체 (가구 + 가구 위 소품)
    drawObjects = map.objects.filter(o => o.layer === "objects");

    // 시작 위치: 현관 매트 앞
    ham.x = 160; ham.y = 1070;
    if (collides(ham.x, ham.y)) { const p = findFree(ham.x, ham.y); ham.x = p.x; ham.y = p.y; }
    resize();
    cam.x = ham.x; cam.y = ham.y - 14; clampCam();
    canvas.focus();
    last = performance.now();
    requestAnimationFrame(frame);
  }

  // ---------------------------------------------------------------- 충돌
  function footRect(x, y) { return { x: x - FOOT_W / 2, y: y - FOOT_H, w: FOOT_W, h: FOOT_H }; }

  function collides(x, y) {
    const r = footRect(x, y), T = map.tile_size;
    if (r.x < 0 || r.y < 0 || r.x + r.w > map.width * T || r.y + r.h > map.height * T) return true;
    for (let ty = Math.floor(r.y / T); ty <= Math.floor((r.y + r.h - 0.001) / T); ty++)
      for (let tx = Math.floor(r.x / T); tx <= Math.floor((r.x + r.w - 0.001) / T); tx++)
        if (solidTiles[ty] && solidTiles[ty][tx]) return true;
    for (const o of objectRects)
      if (r.x < o.x + o.w && r.x + r.w > o.x && r.y < o.y + o.h && r.y + r.h > o.y) return true;
    return false;
  }

  function findFree(x, y) {
    for (let d = 0; d < 200; d += 4)
      for (const [dx, dy] of [[d, 0], [-d, 0], [0, d], [0, -d]]) if (!collides(x + dx, y + dy)) return { x: x + dx, y: y + dy };
    return { x, y };
  }

  // 축을 나눠 1px 이하 단위로 밀어 보고, 막히면 그 축만 멈춘다 → 벽을 따라 미끄러짐
  function moveAxis(dist, axis, nudge) {
    let left = Math.abs(dist); const s = Math.sign(dist);
    while (left > 0) {
      const step = Math.min(1, left) * s;
      const nx = axis === "x" ? ham.x + step : ham.x, ny = axis === "y" ? ham.y + step : ham.y;
      if (collides(nx, ny)) {
        // 모서리 보정: 한 방향으로만 갈 때 4px 이내로 비켜서면 지나갈 수 있으면 그쪽으로 살짝 민다
        if (nudge) {
          for (const d of [1, -1, 2, -2, 3, -3, 4, -4]) {
            const ox = axis === "x" ? 0 : d, oy = axis === "x" ? d : 0;
            if (!collides(nx + ox, ny + oy)) {
              const px = ham.x + Math.sign(ox) * Math.min(1, left), py = ham.y + Math.sign(oy) * Math.min(1, left);
              if (!collides(px, py)) { ham.x = px; ham.y = py; }
              return false;
            }
          }
        }
        return false;
      }
      ham.x = nx; ham.y = ny; left -= Math.abs(step);
    }
    return true;
  }

  // ---------------------------------------------------------------- 입력
  addEventListener("keydown", e => {
    const d = KEY_DIR[e.key];
    if (d) {
      e.preventDefault();               // 방향키로 페이지가 스크롤되지 않게
      if (!held.includes(d)) held.push(d);
    } else if (e.key === " " || e.key === "PageUp" || e.key === "PageDown" || e.key === "Home" || e.key === "End") {
      e.preventDefault();
    } else if (e.key === "F2") {        // 개발용: 충돌 상자 보기
      debug.collision = !debug.collision; e.preventDefault();
    }
  }, { passive: false });
  addEventListener("keyup", e => {
    const d = KEY_DIR[e.key];
    if (d) { e.preventDefault(); const i = held.indexOf(d); if (i >= 0) held.splice(i, 1); }
  }, { passive: false });
  addEventListener("blur", () => { held.length = 0; });   // 창을 벗어나면 키가 눌린 채로 남지 않게
  addEventListener("wheel", e => e.preventDefault(), { passive: false });
  canvas.addEventListener("pointerdown", () => canvas.focus());

  // ---------------------------------------------------------------- 갱신
  function update(dt) {
    let ix = 0, iy = 0;
    if (held.includes("left")) ix -= 1;
    if (held.includes("right")) ix += 1;
    if (held.includes("up")) iy -= 1;
    if (held.includes("down")) iy += 1;
    const len = Math.hypot(ix, iy);
    ham.moving = len > 0;
    if (ham.moving) {
      // 대각선도 같은 속도
      ham.vx = ix / len * SPEED; ham.vy = iy / len * SPEED;
      moveAxis(ham.vx * dt, "x", iy === 0);
      moveAxis(ham.vy * dt, "y", ix === 0);
      // 바라보는 방향: 지금 눌린 키 중 가장 나중에 누른 것 (반대키가 같이 눌려 상쇄되면 그 다음)
      for (let i = held.length - 1; i >= 0; i--) {
        const d = held[i];
        if ((d === "left" && ix < 0) || (d === "right" && ix > 0) || (d === "up" && iy < 0) || (d === "down" && iy > 0)) { ham.facing = d; break; }
      }
      ham.walkT += dt; ham.idleT = 0;
    } else {
      ham.vx = ham.vy = 0;              // 손을 떼면 즉시 정지
      ham.walkT = 0; ham.idleT += dt;
    }
    updateCamera(dt);
  }

  function updateCamera(dt) {
    const tx = ham.x + (ham.moving ? ham.vx / SPEED * LOOK_AHEAD : 0);
    const ty = ham.y - 14 + (ham.moving ? ham.vy / SPEED * LOOK_AHEAD : 0);
    const k = 1 - Math.exp(-CAM_FOLLOW * dt);
    cam.x += (tx - cam.x) * k; cam.y += (ty - cam.y) * k;
    clampCam();
  }

  function clampCam() {
    const W = map.width * map.tile_size, H = map.height * map.tile_size;
    cam.x = viewW >= W ? W / 2 : Math.min(W - viewW / 2, Math.max(viewW / 2, cam.x));
    cam.y = viewH >= H ? H / 2 : Math.min(H - viewH / 2, Math.max(viewH / 2, cam.y));
  }

  function hamFrame() {
    if (ham.moving) return Math.floor(ham.walkT * WALK_FPS) % 4;
    const total = IDLE_SEQ.reduce((a, s) => a + s[1], 0);
    let t = ham.idleT % total;
    for (const [f, d] of IDLE_SEQ) { if (t < d) return 4 + f; t -= d; }
    return 4;
  }

  // ---------------------------------------------------------------- 그리기
  function resize() {
    const dpr = window.devicePixelRatio || 1;
    canvas.width = Math.round(innerWidth * dpr); canvas.height = Math.round(innerHeight * dpr);
    // 정수 배율만 써서 픽셀이 흐려지지 않게 (기기 픽셀 기준)
    const T = 32;
    zoom = Math.max(2, Math.min(8, Math.floor(Math.min(canvas.width / (T * VIEW_TILES_W), canvas.height / (T * VIEW_TILES_H)) + 0.25)));
    viewW = canvas.width / zoom; viewH = canvas.height / zoom;
    if (map) clampCam();
  }
  addEventListener("resize", resize);

  function drawHamster(alpha) {
    const f = hamFrame(), row = DIR_ROW[ham.facing];
    const sx = f * CELL, sy = row * CELL;
    // 화면 픽셀 단위로 맞춰 떨림 없이
    const px = Math.round((ham.x - ANCHOR_X) * zoom) / zoom, py = Math.round((ham.y - ANCHOR_Y) * zoom) / zoom;
    ctx.globalAlpha = alpha;
    ctx.drawImage(sheet, sx, sy, CELL, CELL, px, py, CELL, CELL);
    ctx.globalAlpha = 1;
  }

  function drawHamsterShadow() {
    ctx.fillStyle = "rgba(58,43,46,.28)";
    ctx.beginPath();
    const w = ham.facing === "left" || ham.facing === "right" ? 8 : 9;
    ctx.ellipse(Math.round(ham.x * zoom) / zoom, Math.round((ham.y - 1) * zoom) / zoom, w, 3, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  function render() {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = "#2a2024"; ctx.fillRect(0, 0, canvas.width, canvas.height);
    const left = cam.x - viewW / 2, top = cam.y - viewH / 2;
    ctx.setTransform(zoom, 0, 0, zoom, -Math.round(left * zoom), -Math.round(top * zoom));
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(staticLayer, 0, 0);

    // 발밑 y 순서로: 가구보다 위(북쪽)에 있으면 가구 뒤/밑에 가려지고, 아래(남쪽)면 앞에 그려진다
    const vis = drawObjects.filter(o => o.x < left + viewW && o.x + o.w > left && o.y < top + viewH && o.y + o.h > top);
    const list = vis.map(o => ({ k: o.sort_y, o }));
    list.push({ k: ham.y, ham: true });
    list.sort((a, b) => a.k - b.k);
    for (const it of list) {
      if (it.ham) { drawHamsterShadow(); drawHamster(1); continue; }
      ctx.drawImage(sprites[it.o.sprite], it.o.x, it.o.y);
    }
    // 가구 밑/뒤에 숨었을 때 위치를 잃지 않도록 옅은 실루엣 (안 가려졌을 땐 같은 그림이라 티가 안 남)
    drawHamster(0.33);

    if (debug.collision) drawCollision(left, top);
  }

  function drawCollision(left, top) {
    const T = map.tile_size;
    ctx.fillStyle = "rgba(230,60,80,.3)";
    for (let y = Math.max(0, Math.floor(top / T)); y < Math.min(map.height, Math.ceil((top + viewH) / T)); y++)
      for (let x = Math.max(0, Math.floor(left / T)); x < Math.min(map.width, Math.ceil((left + viewW) / T)); x++)
        if (solidTiles[y][x]) ctx.fillRect(x * T, y * T, T, T);
    ctx.fillStyle = "rgba(60,160,255,.45)";
    for (const r of objectRects) ctx.fillRect(r.x, r.y, r.w, r.h);
    const f = footRect(ham.x, ham.y);
    ctx.fillStyle = "rgba(80,255,120,.6)"; ctx.fillRect(f.x, f.y, f.w, f.h);
  }

  // ---------------------------------------------------------------- 루프
  let last = 0;
  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    update(dt);
    render();
    requestAnimationFrame(frame);
  }

  // 자동 테스트용 (게임 화면에는 영향 없음)
  window.__hamfia = {
    get state() { return { x: ham.x, y: ham.y, facing: ham.facing, moving: ham.moving, frame: hamFrame(), cam: { ...cam }, zoom, viewW, viewH, held: [...held] }; },
    collides: (x, y) => collides(x, y),
    teleport(x, y) { ham.x = x; ham.y = y; },
    snapCamera() { cam.x = ham.x; cam.y = ham.y - 14; clampCam(); },
    step(dt) { update(dt); },
    map: () => map,
  };

  init().catch(err => { console.error(err); });
})();
