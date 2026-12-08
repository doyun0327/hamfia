"""대장 햄찌(assets/sprites/hamster/mcp/hamster_leader_32.png) 4방향 걷기/대기 시트.

기존 정면 그림을 그대로 쓰고, 같은 픽셀·색으로 뒷모습과 옆모습을 만든다.
시트: 32×32 칸, 행 = down, up, left, right / 열 = walk0..3, idle0..3
  walk: 0·2 = 다리 번갈아 내딛기, 1·3 = 지나가는 자세(몸 1px 올라감)
  idle: 0 기본, 1 숨쉬기(몸 1px 내려감), 2 귀 까딱, 3 눈 깜빡
발밑 기준점: 칸 안의 (16, 31).

사용: python tools/house_art/leader_sheet.py → build/house_raw/leader_sheet.png
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "assets" / "sprites" / "hamster" / "mcp" / "hamster_leader_32.png"
OUT = ROOT / "build" / "house_raw" / "leader_sheet.png"

COL = {
    "o": "#2b1a18", "K": "#3e2e30", "B": "#4e4043", "G": "#6e6263", "h": "#4a2e25", "H": "#6b4238",
    "L": "#905e53", "S": "#fde8e2", "s": "#e8c6bc", "c": "#fc9aa4", "n": "#f08591", "w": "#ffffff",
    "y": "#ece8e2", "t": "#f2e3dc", "b": "#c8a88a", "R": "#d0302c", "l": "#f0624c", "d": "#8e1c1c",
    "W": "#c8c2ba",
}
W28 = 28


def read_front(src=SRC):
    im = Image.open(src).convert("RGBA")
    inv = {tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)): k for k, v in COL.items()}
    rows = []
    for y in range(im.height):
        r = ""
        for x in range(im.width):
            p = im.getpixel((x, y))
            r += "_" if p[3] == 0 else inv[p[:3]]
        rows.append(r)
    return rows


def setc(g, x, y, ch):
    if 0 <= y < len(g) and 0 <= x < W28:
        g[y] = g[y][:x] + ch + g[y][x + 1:]


# ---------------------------------------------------------------- 뒷모습
def make_back(front, scarf=True):
    g = [r[::-1] for r in front[:10]] + front[10:]          # 두건 매듭이 반대쪽(왼쪽)으로
    hair = "HHLHHHHHHLHHHHHHHLHHHHHH"
    for y in range(7, 15):                                    # 얼굴 → 뒤통수 머리카락
        x0, x1 = (3, 24) if y < 14 else (4, 23)
        row = list(g[y])
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                row[x] = "h"
            elif (x + (y // 3)) % 5 == 0:
                row[x] = "h"
            elif y <= 8 and (x * 3 + y) % 7 == 0:
                row[x] = "L"
            else:
                row[x] = "H"
        g[y] = "".join(row)
    g[15] = "____oo" + "hHHHHHHHHHHHHHHh" + "oo____"
    if scarf:  # 스카프 뒷면
        g[18] = "____oo" + "d" * 16 + "oo____"
    else:      # 동료: 줄무늬 옷깃
        g[17] = "_____o" + "B" * 16 + "o_____"
        g[18] = "____o" + "y" * 18 + "o____"
    body = {19: "B", 20: "y", 21: "B", 22: "y", 23: "B"}
    for y, c in body.items():
        g[y] = "____o" + c * 18 + "o____"
    for (x, y) in [(19, 19), (18, 20), (17, 21), (16, 22), (15, 23)]:
        setc(g, x, y, "L")                                     # 가방끈
    if scarf:  # 가운데 매듭 꼬리
        for y in (19, 20):
            for x, ch in zip(range(12, 16), "oRdo"):
                setc(g, x, y, ch)
        setc(g, 13, 18, "R"); setc(g, 14, 18, "R")
        setc(g, 13, 21, "o"); setc(g, 14, 21, "o")
    g[24] = "____oSo" + "B" + "K" * 13 + "oSo____"
    g[25] = "_____oo" + "B" + "K" * 13 + "oo_____"
    g[26] = "______o" + "B" + "K" * 13 + "o______"
    return g


# ---------------------------------------------------------------- 옆모습(오른쪽)
SIDE_HEAD = [
    "________ooooo_____ooooo_____",
    "_______oHHHHHoooooHHHHHo____",
    "_______oHcccHoBGGGoHcccHo___",
    "______oHccoBBBBGGBBBoccHo___",
    "_____oHoBBBBBBBBBBBBBBoHo___",
    "__ooooKBBBBBBBBBBBBBBBBo____",
    "__oGoKKKKKKKKKKKKKKKKKKo____",
    "__oBohHHHHHHHHHHHHHHHHHo____",
    "__oBohHHLHHHHHHLHHSHHSHo____",
    "___oohHHHHHHHSHSSHSSHSSo____",
    "_____ohHHHHHHSSSSSSSwoSSo___",
    "_____ohHHHHHHSSSSSSSooSSo___",
    "_____ohHHHHHhSSSSSccSSSSno__",
    "_____ohHHHHhSSSSSSccSSoSSo__",
    "______ohHHhSSSSSSSSSSSSSo___",
    "_______oohsSSSSSSSSSSSoo____",
    "______oRlRRRlRRRRRRRo_______",
    "____ooRdRRRRRRRRRRRRdo______",
    "___oRRoddddddddddddddo______",
]


SIDE_NECK_PLAIN = [
    "______ooooooooooooooo_______",
    "______oBBBBBBBBBBBBBo_______",
    "______oyyyyyyyyyyyyyo_______",
]


def make_side(phase, bob, arm, scarf=True):
    """phase: 0 중립, 1 앞발 앞으로, -1 반대. 반환: 28×32 오른쪽 보기 격자."""
    g = ["_" * W28 for _ in range(32)]
    # 다리 (먼 다리 먼저, 가까운 다리 나중)
    far_x, near_x = {0: (8, 12), 1: (6, 14), -1: (14, 6)}[phase]
    for lx, fill in ((far_x, "K"), (near_x, "B")):
        for y in range(26, 29):
            for x, ch in zip(range(lx, lx + 6), "o" + fill + "KKKo"):
                setc(g, x, y, ch)
        for x, ch in zip(range(lx, lx + 8), "oBBBBBBo"):
            setc(g, x, 29, ch)
        for x, ch in zip(range(lx, lx + 8), "oWWWWWWo"):
            setc(g, x, 30, ch)
        for x in range(lx + 1, lx + 7):
            setc(g, x, 31, "o")
    # 허리(바지)
    y0 = 25 + bob
    for x in range(6, 21):
        setc(g, x, y0, "o" if x in (6, 20) else ("B" if x == 7 else "K"))
    # 몸통 줄무늬
    for i, y in enumerate(range(19 + bob, 25 + bob)):
        for x in range(6, 21):
            setc(g, x, y, "o" if x in (6, 20) else ("B" if i % 2 == 0 else "y"))
    # 가방끈 + 가방(앞쪽 허리)
    for (x, y) in [(11, 19), (12, 20), (13, 20), (14, 21), (15, 21)]:
        setc(g, x, y + bob, "L")
    for x, ch in zip(range(16, 20), "_oo_"):
        if ch != "_":
            setc(g, x, 21 + bob, ch)
    for dy, pat in enumerate(["otto", "otto", "obbo", "oooo"]):
        for x, ch in zip(range(16, 20), pat):
            setc(g, x, 22 + bob + dy, ch)
    # 머리 + 스카프
    for y, r in enumerate(SIDE_HEAD[:16] + (SIDE_HEAD[16:] if scarf else SIDE_NECK_PLAIN)):
        for x, ch in enumerate(r):
            if ch != "_":
                setc(g, x, y + bob, ch)
    # 팔(앞에 보이는 쪽) + 손
    ax = 11 + arm
    for y in range(20 + bob, 25 + bob):
        stripe = "B" if (y - bob) % 2 == 1 else "y"
        setc(g, ax, y, stripe); setc(g, ax + 1, y, stripe); setc(g, ax + 2, y, stripe); setc(g, ax + 3, y, "o")
        setc(g, ax - 1, y, "K")
    for x, ch in zip(range(ax - 1, ax + 4), "oSSSo"):
        setc(g, x, 25 + bob, ch)
    for x in range(ax, ax + 3):
        setc(g, x, 26 + bob, "o")
    return g


# ---------------------------------------------------------------- 동작 변형
def shift_upper(g, dy, cut):
    """cut 위쪽 행 전체를 dy 만큼 올리거나 내린다 (빈 줄은 원래 행으로 메움)."""
    out = list(g)
    upper = g[:cut]
    for y in range(cut):
        ny = y + dy
        if 0 <= ny < len(g):
            out[ny] = merge(out[ny] if ny >= cut else "_" * W28, upper[y])
    if dy < 0:
        out[cut - 1] = merge(g[cut], out[cut - 1]) if cut < len(g) else out[cut - 1]
    if dy > 0:
        out[0] = "_" * W28
    return out


def merge(base, top):
    return "".join(t if t != "_" else b for b, t in zip(base, top))


def lift_leg(g, x0, x1, rows=(27, 31)):
    out = list(g)
    for y in range(rows[0], rows[1] + 1):
        seg = g[y][x0:x1 + 1]
        out[y - 1] = out[y - 1][:x0] + seg + out[y - 1][x1 + 1:]
    out[rows[1]] = out[rows[1]][:x0] + "_" * (x1 - x0 + 1) + out[rows[1]][x1 + 1:]
    return out


def ear_dip(g, x0, x1):
    out = list(g)
    for x in range(x0, x1 + 1):
        if out[0][x] == "o":
            setc(out, x, 0, "_")
            if out[1][x] not in "_o":
                setc(out, x, 1, "o")
    return out


def blink(g, eyes):
    out = list(g)
    for x, y in eyes:
        setc(out, x, y, "S"); setc(out, x + 1, y, "S")
        setc(out, x, y + 1, "o"); setc(out, x + 1, y + 1, "o")
    return out


def frames_front(f):
    walk = [lift_leg(f, 5, 13), shift_upper(f, -1, 26), lift_leg(f, 14, 22), shift_upper(f, -1, 26)]
    idle = [f, shift_upper(f, 1, 24), ear_dip(f, 2, 8), blink(f, [(8, 10), (18, 10)])]
    return walk + idle


def frames_back(b):
    walk = [lift_leg(b, 5, 13), shift_upper(b, -1, 26), lift_leg(b, 14, 22), shift_upper(b, -1, 26)]
    idle = [b, shift_upper(b, 1, 24), ear_dip(b, 19, 25), b]
    return walk + idle


def frames_side(scarf=True):
    walk = [make_side(1, 0, 1, scarf), make_side(0, -1, 0, scarf), make_side(-1, 0, -1, scarf), make_side(0, -1, 0, scarf)]
    base = make_side(0, 0, 0, scarf)
    idle = [base, shift_upper(base, 1, 24), ear_dip(base, 8, 12), blink(base, [(20, 10)])]
    return walk + idle


def render(rows_list, hair=None):
    sheet = Image.new("RGBA", (32 * 8, 32 * 4), (0, 0, 0, 0))
    rgb = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for k, v in COL.items()}
    hair_rgb = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for k, v in (hair or {}).items()}
    for r, frames in enumerate(rows_list):
        for c, g in enumerate(frames):
            assert len(g) == 32 and all(len(x) == W28 for x in g), (r, c)
            for y, row in enumerate(g):
                for x, ch in enumerate(row):
                    if ch != "_":
                        col = hair_rgb[ch] if (y <= 16 and ch in hair_rgb) else rgb[ch]
                        sheet.putpixel((c * 32 + 2 + x, r * 32 + y), col)
    return sheet


# 동료 털색 (머리카락·귀 = h 진함, H 기본, L 밝음). 기존 HamsterLook.FOLLOWER_LOOKS 와 같은 ID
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
MEMBER_SRC = ROOT / "assets" / "sprites" / "hamster" / "mcp" / "hamster_brown_32.png"


def build(scarf=True, front_src=SRC, hair=None):
    front = read_front(front_src)
    back = make_back(front, scarf)
    side = frames_side(scarf)
    left = [[row[::-1] for row in g] for g in side]
    return render([frames_front(front), frames_back(back), left, side], hair)


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    build().save(OUT)
    print(OUT)
    walk = ROOT / "assets" / "sprites" / "hamster" / "walk"
    for look, (h, H, L) in MEMBER_FURS.items():
        path = walk / f"member_{look}_4dir.png"
        build(False, MEMBER_SRC, {"h": h, "H": H, "L": L}).save(path)
    print("members:", len(MEMBER_FURS), "->", walk)
