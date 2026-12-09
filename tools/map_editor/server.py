"""가구 배치 편집기 서버 (1980년대 집, house_1980).

실행: python tools/map_editor/server.py   → 브라우저에서 http://127.0.0.1:8790
- 왼쪽 목록에서 가구 그림을 골라 놓고, 끌어서 옮기고, [맵에 반영] 을 누르면
  tools/house1980/layout.json 저장 → build_map.py(맵·그림자) → build_stage.py(뒤질 곳·물건 자리) →
  Godot 가져오기(--import) → docs/maps/house_1980_preview.png 까지 다시 만든다.
- [경로 검사] 는 Godot 로 판을 열어 물건·뒤질 곳이 출구까지 갈 수 있는지 본다 (tools/map_editor/PathProbe.tscn).
개발용 도구라 게임 다국어(I18n) 대상이 아니다.
"""
import json
import shutil
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TOOLS = ROOT / "tools" / "house1980"
MAP_DIR = ROOT / "assets" / "chapter1_1980s" / "map"
PROPS = MAP_DIR / "props"
LAYOUT = TOOLS / "layout.json"
PREVIEW = ROOT / "docs" / "maps" / "house_1980_preview.png"
PORT = 8790
PY = sys.executable

sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(ROOT / "tools" / "mart"))
import catalog as CAT  # noqa: E402


def run(args, timeout=600):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return p.returncode, (p.stdout + p.stderr).strip()


def godot():
    return shutil.which("godot_console") or shutil.which("godot")


def required_ids():
    """판(build_stage.py)이 쓰는 가구 id (뒤질 곳·물건 자리·쪽지). 지워도 되지만, 거기 있던 물건은 바닥으로 옮겨진다"""
    src = (TOOLS / "build_stage.py").read_text(encoding="utf-8")
    ns = {}
    start = src.index("SPOTS = {")
    end = src.index("def front(")
    exec(src[start:end], ns)
    ids = set(ns["SPOTS"]) | {o for o, _ in ns["ON_TOP"]} | {o for _, o, _ in ns["NOTES"]}
    for _, spots in ns["HIDDEN"]:
        ids |= set(spots)
    return sorted(ids)


def props():
    return {k: {"w": v["w"], "h": v["h"], "kind": v["kind"], "coll": v["coll"], "open": v["open"],
                "chapter": v["chapter"], "url": f"/img/{v['chapter']}/{v['path'].name}"}
            for k, v in CAT.catalog().items()}


def background():
    """바닥 + 벽 타일만 (가구 없이)"""
    d = json.loads((MAP_DIR / "map.json").read_text(encoding="utf-8"))
    T = d["tile_size"]
    ts = Image.open(MAP_DIR / d["tileset"]["image"]).convert("RGBA")
    cols = d["tileset"]["columns"]
    im = Image.new("RGBA", (d["width"] * T, d["height"] * T), (20, 16, 20, 255))
    for layer in ("floor", "walls"):
        for y, row in enumerate(d["layers"][layer]):
            for x, i in enumerate(row):
                if i >= 0:
                    im.alpha_composite(ts.crop(((i % cols) * T, (i // cols) * T, (i % cols) * T + T, (i // cols) * T + T)), (x * T, y * T))
    buf = BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue(), d


def preview():
    bg, d = background()
    im = Image.open(BytesIO(bg)).convert("RGBA")
    for layer in ("wall_decor", "rugs"):
        for o in d["objects"]:
            if o["layer"] == layer:
                im.alpha_composite(Image.open(MAP_DIR / o["sprite"]).convert("RGBA"), (o["x"], o["y"]))
    im.alpha_composite(Image.open(MAP_DIR / d["shadows"]).convert("RGBA"))
    for o in sorted([o for o in d["objects"] if o["layer"] == "objects"], key=lambda o: o["sort_y"]):
        im.alpha_composite(Image.open(MAP_DIR / o["sprite"]).convert("RGBA"), (o["x"], o["y"]))
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    im.save(PREVIEW)


def save(layout):
    gone = set(required_ids()) - {o["id"] for o in layout}
    ids = [o["id"] for o in layout]
    if len(ids) != len(set(ids)):
        return False, "같은 id 가 두 번 있어요"
    pr = props()
    for o in layout:
        if o["sprite"] not in pr:
            return False, "없는 그림: " + o["sprite"]
    LAYOUT.write_text(json.dumps([{"id": o["id"], "sprite": o["sprite"], "x": int(o["x"]), "y": int(o["y"])} for o in layout],
                                 ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    log = ["지운 판 가구: " + ", ".join(sorted(gone)) + " → 그 가구에 있던 물건은 바닥으로 옮김"] if gone else []
    for script in ("build_map.py", "build_stage.py"):
        code, out = run([PY, str(TOOLS / script)])
        log.append(f"$ {script}\n{out}")
        if code:
            return False, "\n".join(log)
    preview()
    g = godot()
    if g:
        code, out = run([g, "--headless", "--path", ".", "--import"], timeout=300)
        log.append("$ godot --import: " + ("ok" if code == 0 else "실패\n" + out[-800:]))
    return True, "\n".join(log)


def probe():
    g = godot()
    if not g:
        return False, "godot_console 을 찾지 못했어요"
    code, out = run([g, "--headless", "--path", ".", "res://tools/map_editor/PathProbe.tscn"], timeout=300)
    lines = [l for l in out.splitlines() if l.startswith("PROBE")]
    ok = bool(lines) and all("BAD=[]" in l for l in lines)
    return ok, "\n".join(lines) or out[-1500:]


class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            return self._send(200, (HERE / "editor.html").read_bytes(), "text/html; charset=utf-8")
        if path == "/api/state":
            _, d = background()
            return self._send(200, {
                "ts": d["tile_size"], "width": d["width"], "height": d["height"],
                "layout": json.loads(LAYOUT.read_text(encoding="utf-8")),
                "props": props(), "required": required_ids(),
                "exit": d["exit_rect"], "spawn": d["spawn"],
                "doors": [dd["rect_tiles"] for dd in d["doors"]],
                "coll": d["collision_tiles"],
            })
        if path == "/bg.png":
            png, _ = background()
            return self._send(200, png, "image/png")
        if path.startswith("/img/"):
            parts = path.split("/")
            folder = dict((k, d) for k, d in CAT.OTHER).get(parts[2], ROOT / "assets" / parts[2] / "map" / "props")
            f = folder / Path(path).name
            if len(parts) == 4 and f.suffix == ".png" and f.exists():
                return self._send(200, f.read_bytes(), "image/png")
        self._send(404, {"error": "not found"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(n) or b"{}")
        try:
            if self.path == "/api/save":
                ok, log = save(data["layout"])
            elif self.path == "/api/probe":
                ok, log = probe()
            else:
                return self._send(404, {"error": "not found"})
        except Exception as e:  # noqa: BLE001
            ok, log = False, repr(e)
        self._send(200, {"ok": ok, "log": log})


if __name__ == "__main__":
    print(f"배치 편집기: http://127.0.0.1:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
