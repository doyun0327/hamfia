"""햄찌 4방향 걷기/대기 시트 (16px 밀도, nearest 2배 → 기존 시트와 같은 형식).

디자인은 leader_sheet.py 의 대장 햄찌 그대로: 귀 달린 검은 두건, 갈색 앞머리, 볼터치,
빨간 스카프(대장만), 흑백 줄무늬 옷, 가방끈, 검은 바지, 흰 운동화.
칸 = 16×16 도트(→ 32×32px), 발밑 기준점 = 도트 (8, 15) → 픽셀 (16, 31).
시트: 행 = down, up, left, right / 열 = walk0..3, idle0..3
  walk: 0·2 = 한쪽 발 들기, 1·3 = 몸 1도트 올라감
  idle: 0 기본, 1 숨쉬기(머리 1도트 내려감), 2 귀 까딱, 3 눈 깜빡

사용: python tools/house_art/hamster16.py → assets/sprites/hamster/walk/*_4dir.png
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WALK = ROOT / "assets" / "sprites" / "hamster" / "walk"
N = 16

COL = {
    "o": "#3b2417",                                     # 외곽선 (맵과 같은 짙은 갈색)
    "K": "#3e2e30", "G": "#6e6263", "e": "#f3b5b8",     # 두건, 두건 빛, 귀 안쪽
    "h": "#4a2e25", "H": "#6b4238", "L": "#905e53",     # 털(머리카락) 진함·기본·밝음
    "S": "#fde8e2", "s": "#e8c6bc", "c": "#f59aa4",     # 피부, 피부 그늘, 볼
    "k": "#2a1a14", "m": "#c8606e",                     # 눈, 입
    "R": "#d0302c", "r": "#f0624c", "d": "#8e1c1c",     # 스카프
    "B": "#4e4043", "y": "#ece8e2", "P": "#2e2426",     # 줄무늬 진함·밝음, 바지
    "w": "#fffaf0", "W": "#b8b0a6", "t": "#b5703c",     # 운동화, 운동화 그늘, 가방끈
}

MEMBER_FURS = {
    "golden": ("#a8721f", "#dca63c", "#f5d070"),
    "white": ("#9a948c", "#c8c2ba", "#ece8e2"),
    "gray": ("#4a4e5a", "#6e7484", "#9aa0ae"),
    "black": ("#262224", "#3e383a", "#5e5658"),
    "cream": ("#a88a62", "#d6b688", "#f0d8b0"),
    "cocoa": ("#5a3a28", "#8c5c40", "#b07a58"),
    "orange": ("#9a4426", "#cc6a36", "#ec9a5c"),
    "silver": ("#6e7484", "#a0a8b6", "#d4d9e2"),
    "choco": ("#2e1c16", "#4a2e22", "#6a4432"),
}


def mirror(half):
    return [r + r[::-1] for r in half]


def put(g, x, y, ch):
    if 0 <= y < len(g) and 0 <= x < N:
        g[y] = g[y][:x] + ch + g[y][x + 1:]


def paint(g, x, y, s):
    for i, ch in enumerate(s):
        if ch != "_":
            put(g, x + i, y, ch)


# ---------------------------------------------------------------- 정면
FRONT_HEAD = mirror([
    "__oo____",
    "_oeKoooo",
    "_oKKKKGK",
    "_oKKKKKK",
    "_ohHHLHH",
    "_ohSSSSS",
    "_ohSkSSS",
    "__oSkSSS",
    "__ocSSSm",
    "___osSSS",
])
FRONT_BODY = {
    "scarf": ["__oRRRRRRRRRRo__", "__oBBBBBRdBBBo__"],
    "plain": ["__oyyyyyyyyyyo__", "__oBBBBBBBBBBo__"],
}
FRONT_LOW = [
    "_oSyyyyyyyyyySo_",
    "__oPPPPPPPPPPo__",
    "___oPPo__oPPo___",
    "___owWo__owWo___",
]


def front(scarf):
    g = FRONT_HEAD + FRONT_BODY["scarf" if scarf else "plain"] + FRONT_LOW
    paint(g, 14, 2, "Ko"); paint(g, 15, 3, "o")          # 두건 매듭 (오른쪽)
    put(g, 5, 11, "t"); put(g, 6, 12, "t")                # 가방끈
    return g


# ---------------------------------------------------------------- 뒷모습
def back(scarf):
    g = front(scarf)
    g = [r[::-1] for r in g[:4]] + g[4:]                  # 매듭이 왼쪽으로
    for y in range(4, 9):
        x0, x1 = (2, 13) if y < 7 else (3, 12)
        for x in range(x0, x1 + 1):
            put(g, x, y, "h" if (x + y) % 4 == 0 else ("L" if y == 4 and x % 3 == 1 else "H"))
    paint(g, 2, 7, "o"); paint(g, 13, 7, "o")
    paint(g, 2, 8, "o"); paint(g, 13, 8, "o")
    paint(g, 3, 9, "ohhhhhhhho")
    if scarf:
        paint(g, 2, 10, "oddddddddddo")
        paint(g, 7, 11, "Rd")
    else:
        paint(g, 2, 10, "oyyyyyyyyyyo")
    put(g, 5, 11, "B"); put(g, 6, 12, "y")
    put(g, 10, 11, "t"); put(g, 9, 12, "t")
    return g


# ---------------------------------------------------------------- 옆모습(오른쪽)
# leader_sheet.py 28px 옆머리를 16 밀도에 다시 찍음: 둥근 뒤통수 + 앞쪽 얼굴, 귀 두 개, 눈·볼·입.
SIDE_HEAD = [
    "____oo__oo______",
    "___oHHooHHo_____",
    "___oeKoBGKeKo___",
    "__ooBBBBBBBBo___",
    "__oKKKKKKKKKo___",
    "__ohHHHHHHSSo___",
    "__ohHHHHSSSSo___",
    "__ohHHHSkSSSo___",
    "___ohHSckSSSo___",
    "____ohSSSSmo____",
]


def side(scarf, phase, bob, arm):
    """phase: 0 모음, 1 앞발 앞으로, -1 반대. bob: 몸 올라감(-1). arm: 팔 흔들기 -1/0/1."""
    g = ["_" * N for _ in range(N)]
    far, near = {0: (5, 7), 1: (4, 8), -1: (8, 4)}[phase]
    for lx, fill, shoe in ((far, "B", "oWWo"), (near, "P", "owwo")):
        paint(g, lx, 14, "o" + fill + fill + "o")
        paint(g, lx, 15, shoe)
    y = 10 + bob
    paint(g, 4, y, "oRRRRRRo" if scarf else "oyyyyyyo")
    if scarf:
        paint(g, 2, y + 1, "odR")
    paint(g, 4, y + 1, "oBBBBBBo")
    paint(g, 4, y + 2, "oyyyyyyo")
    paint(g, 4, y + 3, "oPPPPPPo")
    put(g, 9, y + 1, "t"); put(g, 10, y + 2, "t")        # 가방끈
    ax = 6 + arm
    paint(g, ax, y + 1, "oBo")
    paint(g, ax, y + 2, "oSo")
    for yy, row in enumerate(SIDE_HEAD):
        paint(g, 0, yy + bob, row)
    return g


# ---------------------------------------------------------------- 동작 변형
def shift_rows(g, dy, upto):
    """0..upto-1 행을 dy 만큼 옮긴다 (빈 곳은 투명)."""
    out = list(g)
    top = g[:upto]
    if dy < 0:
        for y in range(upto):
            out[y] = "_" * N
        for y, r in enumerate(top):
            ny = y + dy
            if ny >= 0:
                out[ny] = r
        out[upto - 1] = merge(g[upto - 1], out[upto - 1]) if dy == -1 else out[upto - 1]
    else:
        for y in range(upto - 1, -1, -1):
            ny = y + dy
            out[ny] = merge(g[ny], top[y]) if ny >= upto else top[y]
        for y in range(dy):
            out[y] = "_" * N
    return out


def merge(base, top):
    return "".join(t if t != "_" else b for b, t in zip(base, top))


def lift(g, x0, x1):
    """x0..x1 다리를 1도트 들어 올린다."""
    out = list(g)
    for y in range(14, 16):
        seg = g[y][x0:x1 + 1]
        out[y - 1] = out[y - 1][:x0] + seg + out[y - 1][x1 + 1:]
    out[15] = out[15][:x0] + "_" * (x1 - x0 + 1) + out[15][x1 + 1:]
    return out


def ear_dip(g, x0, x1):
    out = list(g)
    for x in range(x0, x1 + 1):
        if out[0][x] == "o":
            put(out, x, 0, "_")
            if out[1][x] not in "_o":
                put(out, x, 1, "o")
    return out


def blink(g):
    out = list(g)
    for y in range(N - 1):
        for x in range(N):
            if out[y][x] == "k" and out[y + 1][x] == "k":
                put(out, x, y, "S")
    return out


def frames_front(f):
    walk = [lift(f, 3, 6), shift_rows(f, -1, 13), lift(f, 9, 12), shift_rows(f, -1, 13)]
    idle = [f, shift_rows(f, 1, 10), ear_dip(f, 1, 4), blink(f)]
    return walk + idle


def frames_back(b):
    walk = [lift(b, 3, 6), shift_rows(b, -1, 13), lift(b, 9, 12), shift_rows(b, -1, 13)]
    idle = [b, shift_rows(b, 1, 10), ear_dip(b, 11, 14), b]
    return walk + idle


def frames_side(scarf):
    walk = [side(scarf, 1, 0, 1), side(scarf, 0, -1, 0), side(scarf, -1, 0, -1), side(scarf, 0, -1, 0)]
    base = side(scarf, 0, 0, 0)
    idle = [base, shift_rows(base, 1, 10), ear_dip(base, 4, 10), blink(base)]
    return walk + idle


def render(rows, fur=None):
    rgb = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for k, v in COL.items()}
    if fur:
        for k, v in zip("hHL", fur):
            rgb[k] = tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    sheet = Image.new("RGBA", (N * 8, N * 4), (0, 0, 0, 0))
    for r, frames in enumerate(rows):
        for c, g in enumerate(frames):
            assert len(g) == N and all(len(x) == N for x in g), (r, c, [len(x) for x in g])
            for y, row in enumerate(g):
                for x, ch in enumerate(row):
                    if ch != "_":
                        sheet.putpixel((c * N + x, r * N + y), rgb[ch])
    return sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)


def build(scarf=True, fur=None):
    f, b = front(scarf), back(scarf)
    right = frames_side(scarf)
    left = [[row[::-1] for row in g] for g in right]
    return render([frames_front(f), frames_back(b), left, right], fur)


if __name__ == "__main__":
    WALK.mkdir(parents=True, exist_ok=True)
    build(True).save(WALK / "leader_4dir.png")
    for look, fur in MEMBER_FURS.items():
        build(False, fur).save(WALK / f"member_{look}_4dir.png")
    print("sheets:", 1 + len(MEMBER_FURS), "->", WALK)
