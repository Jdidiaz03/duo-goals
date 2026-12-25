"""Duo Goals "Gym Buddies" sprite generator.

Draws each animal frame by frame on a 48x48 pixel grid (parts with outlines and
1-px shading, like hand-made pixel art), then writes:
  out/<animal>.png          sprite sheet (transparent, rows = action x body size)
  out/<animal>.json         row map {action: {row, frames, ms}}
  out/preview_<animal>_*.gif  scaled-up previews on white
  out/sheet_<animal>.png    scaled contact sheet for review
Usage: python3 make_sprites.py [bear|ape|cat ...]
"""
import json, math, os, sys
from PIL import Image

W = H = 48
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
SCALE = 6


def hx(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


# ---------- pixel shape helpers (sets of (x, y)) ----------
def ellipse(cx, cy, rx, ry):
    s = set()
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x + .5 - cx) / max(rx, .1)
            dy = (y + .5 - cy) / max(ry, .1)
            if dx * dx + dy * dy <= 1.0:
                s.add((x, y))
    return s


def disc(cx, cy, r):
    return ellipse(cx, cy, r, r)


def capsule(x1, y1, x2, y2, r):
    s = set()
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2) + 1)
    for i in range(n + 1):
        t = i / n
        s |= disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r)
    return s


def rect(x0, y0, x1, y1):
    return {(x, y) for x in range(int(x0), int(x1) + 1) for y in range(int(y0), int(y1) + 1)}


class Frame:
    def __init__(self):
        self.px = {}

    def part(self, shape, base, shade, light, outline, clip=None):
        """Paint a part: outline ring, fill, 1-px shade (bottom/right), highlight (top/left)."""
        if clip is not None:
            shape = shape & clip
        if outline:
            for (x, y) in shape:
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + d[0], y + d[1])
                    if q not in shape:
                        self.put(q, outline)
        for p in shape:
            x, y = p
            c = base
            if shade and ((x + 1, y) not in shape or (x, y + 1) not in shape):
                c = shade
            elif light and ((x - 1, y) not in shape and (x, y - 1) not in shape):
                c = light
            self.put(p, c)

    def fill(self, shape, color):
        for p in shape:
            self.put(p, color)

    def put(self, p, c):
        x, y = p
        if 0 <= x < W and 0 <= y < H:
            self.px[(x, y)] = c

    def image(self):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for (x, y), c in self.px.items():
            im.putpixel((x, y), c)
        return im


# ---------- animals ----------
OUTLINE = hx("#24170f")
ANIMALS = {
    "bear": dict(fur="#9a6232", furS="#74461f", furL="#b77d47", face="#e0bc8f", faceS="#c49a6c",
                 ear="inner", nose="#2b1a10", tank="#d94a3d", tankS="#a8342b", shorts="#2f4a80",
                 shortsS="#22375f", head=(7.2, 6.6), earR=2.6),
    "ape": dict(fur="#4b4652", furS="#35313b", furL="#625c6b", face="#d6b08a", faceS="#b48e68",
                ear="side", nose="#3a2a22", tank="#f2c230", tankS="#c99a17", shorts="#2c2c34",
                shortsS="#1d1d23", head=(6.8, 6.8), earR=2.2),
    "cat": dict(fur="#e48b3a", furS="#bd6a22", furL="#f3a55e", face="#fbe6cf", faceS="#e9c9a6",
                ear="pointy", nose="#e0707a", tank="#3d7dd8", tankS="#2b5ea8", shorts="#343a46",
                shortsS="#23272f", head=(6.8, 6.2), earR=2.4, stripes=True),
}

# body size by stage 0..3 (skinny, fit, buff, huge)
STAGES = [
    dict(tw=11, th=11, arm=1.4, bi=0.0, leg=1.6, sh=0, wa=0.82),
    dict(tw=13, th=12, arm=1.7, bi=0.5, leg=1.8, sh=1, wa=0.72),
    dict(tw=15, th=12, arm=2.0, bi=1.0, leg=2.1, sh=1, wa=0.66),
    dict(tw=17, th=12, arm=2.4, bi=1.5, leg=2.4, sh=2, wa=0.60),
    dict(tw=20, th=13, arm=2.8, bi=2.1, leg=2.7, sh=3, wa=0.56),
]

GREY, GREYS, PLATE, PLATES = hx("#b9bec7"), hx("#868c97"), hx("#3b3f47"), hx("#25282e")
WHITE = hx("#ffffff")
BAND, BANDS = hx("#e23b3b"), hx("#b12a2a")


def draw(animal, stage, pose):
    """pose keys: up (upper-body lift px), la/ra (upper-arm angle deg from down, + = outward),
    lf/rf (forearm angle), eyes ('open'|'blink'|'happy'|'strain'), db (bool dumbbells),
    crouch (px), mouth ('smile'|'open'|'flat'), sweat (bool), flex (bool)"""
    A = ANIMALS[animal]
    S = STAGES[stage]
    f = Frame()
    fur, furS, furL = hx(A["fur"]), hx(A["furS"]), hx(A["furL"])
    cx = 24
    ground = 45
    crouch = pose.get("crouch", 0)
    up = pose.get("up", 0)

    # legs + feet
    hipY = 35 + crouch
    legx = 3 + S["tw"] * 0.12
    for sgn in (-1, 1):
        kneeOut = crouch * 0.9
        x = cx + sgn * legx
        f.part(capsule(x, hipY, x + sgn * kneeOut, ground - 2, S["leg"]), fur, furS, furL, OUTLINE)
        f.part(ellipse(x + sgn * (kneeOut + 0.5), ground - 0.5, S["leg"] + 1.2, 1.4),
               hx(A["furS"]), None, None, OUTLINE)
    # shorts
    wh = S["tw"] / 2 * S["wa"]
    shorts = {(x, y) for y in range(int(hipY - 2), int(hipY + 3)) for x in range(int(cx - wh) - 1, int(cx + wh) + 1)
              if abs(x + .5 - (cx - .5)) <= wh + 0.3}
    for sgn in (-1, 1):
        x = cx + sgn * legx
        shorts |= capsule(x, hipY, x + sgn * crouch * 0.4, hipY + 3, S["leg"] + 0.8)
    f.part(shorts, hx(A["shorts"]), hx(A["shortsS"]), None, OUTLINE)

    # torso
    topY = 23 - up + crouch
    botY = hipY - 1
    # V-shaped torso: broad chest tapering to a narrow waist (no belly)
    c0 = cx - 0.5
    waist = S["tw"] / 2 * S["wa"]
    torso = set()
    for y in range(int(topY), int(botY) + 1):
        t = (y - topY) / max(1, botY - topY)
        hw = S["tw"] / 2 - (S["tw"] / 2 - waist) * min(1.0, t * 1.2)
        if y == int(topY):
            hw -= 1.6
        elif y == int(topY) + 1:
            hw -= 0.5
        torso |= {(x, y) for x in range(int(c0 - hw) - 1, int(c0 + hw) + 2) if abs(x + .5 - c0) <= hw}
    f.part(torso, fur, furS, furL, OUTLINE)
    # tank top: torso minus armholes, plus straps
    tank = {p for p in torso if p[1] >= topY + 3}
    strap = int(S["tw"] / 2 - 3)
    for sgn in (-1, 1):
        sx = cx - 0.5 + sgn * strap
        tank |= {p for p in torso if abs(p[0] + .5 - sx) <= 1.2 and p[1] < topY + 3}
    tank -= {p for p in torso if p[1] < topY + 2 and abs(p[0] + .5 - (cx - 0.5)) < strap - 1}
    f.part(tank, hx(A["tank"]), hx(A["tankS"]), None, None)
    if stage >= 2:  # pec line
        f.fill({(x, topY + 5) for x in range(int(cx - 3), int(cx + 2)) if (x, topY + 5) in tank and x != int(cx - .5)},
               hx(A["tankS"]))

    # arm geometry (drawn later)
    shY = topY + 2.5
    shX = S["tw"] / 2 + S["arm"] * 0.55
    L1, L2 = 6.5, 6.0
    geo = []
    for sgn, ua, fa in ((-1, pose.get("la", 12), pose.get("lf", 12)), (1, pose.get("ra", 12), pose.get("rf", 12))):
        sx, sy = cx - .5 + sgn * shX, shY
        a1 = math.radians(ua)
        exx, eyy = sx + sgn * math.sin(a1) * L1, sy + math.cos(a1) * L1
        a2 = math.radians(fa)
        fl = pose.get("fl", 1.0)
        hxx, hyy = exx + sgn * math.sin(a2) * L2 * fl, eyy + math.cos(a2) * L2 * fl
        geo.append((sgn, sx, sy, exx, eyy, hxx, hyy))
    barY = sum(g[6] for g in geo) / 2
    if pose.get("bar") == "back":
        barbell(f, barY, pose.get("plates", 1))

    # head
    hy = 15 - up + crouch
    rx, ry = A["head"]
    rx += S["sh"] * 0.15
    if A["ear"] == "inner":
        for sgn in (-1, 1):
            e = disc(cx - .5 + sgn * 5.2, hy - 5, A["earR"])
            f.part(e, fur, furS, None, OUTLINE)
            f.fill(disc(cx - .5 + sgn * 5.2, hy - 4.6, 1.1), hx(A["face"]))
    elif A["ear"] == "pointy":
        for sgn in (-1, 1):
            tri = set()
            for k in range(6):
                w = (5 - k) * 0.55
                ex = cx - .5 + sgn * 4.4 + sgn * k * 0.25
                tri |= {(x, int(hy - 4 - k)) for x in range(int(ex - w), int(ex + w) + 1)}
            f.part(tri, fur, furS, None, OUTLINE)
            f.fill({(int(cx - .5 + sgn * 4.6), int(hy - 6)), (int(cx - .5 + sgn * 4.6), int(hy - 5))}, hx(A["nose"]))
    head = ellipse(cx - .5, hy, rx, ry)
    if A["ear"] == "side":
        for sgn in (-1, 1):
            f.part(disc(cx - .5 + sgn * (rx + 0.6), hy, A["earR"]), fur, furS, None, OUTLINE)
            f.fill(disc(cx - .5 + sgn * (rx + 0.6), hy, 1.0), hx(A["face"]))
    f.part(head, fur, furS, furL, OUTLINE)
    if A.get("stripes"):
        for dx in (-2, 0, 2):
            f.fill({(int(cx - .5 + dx), int(hy - ry + 1)), (int(cx - .5 + dx), int(hy - ry + 2))}, furS)
        for sgn in (-1, 1):
            f.fill({(int(cx - .5 + sgn * (rx - 1)), int(hy)), (int(cx - .5 + sgn * (rx - 2)), int(hy))}, furS)
    if animal == "ape":
        face = ellipse(cx - .5, hy + 1.2, rx - 1.6, ry - 2.0) | ellipse(cx - 2.3, hy - 1.2, 2.2, 2.0) | \
            ellipse(cx + 1.3, hy - 1.2, 2.2, 2.0)
        f.part(face, hx(A["face"]), hx(A["faceS"]), None, None)
        f.fill(rect(cx - 4, hy - 3.6, cx + 3, hy - 3.6), furS)  # brow
    else:
        f.part(ellipse(cx - .5, hy + 2.6, 3.4, 2.4), hx(A["face"]), hx(A["faceS"]), None, None)
    # headband (huge stage)
    if stage == len(STAGES) - 1:
        band = {p for p in head if hy - 4 <= p[1] <= hy - 3}
        f.part(band, BAND, BANDS, None, None)
        f.fill({(int(cx + rx), int(hy - 4)), (int(cx + rx + 1), int(hy - 5)), (int(cx + rx + 1), int(hy - 3))}, BAND)
    # eyes
    ey = int(hy - 1)
    eyes = pose.get("eyes", "open")
    ink = OUTLINE
    for sgn in (-1, 1):
        ex = int(cx - .5 + sgn * 2.8)
        if eyes == "open":
            f.fill({(ex, ey), (ex, ey + 1), (ex + (1 if sgn < 0 else -1) * 0, ey)}, ink)
            f.put((ex, ey), ink)
            f.put((ex, ey - 0), ink)
            f.put((ex + (1 if sgn > 0 else 0) - (0 if sgn > 0 else 0), ey), ink)
            f.put((ex, ey), WHITE if False else ink)
        elif eyes == "blink":
            f.fill({(ex - 1, ey + 1), (ex, ey + 1), (ex + 1, ey + 1)}, ink)
        elif eyes == "happy":
            f.fill({(ex - 1, ey + 1), (ex, ey), (ex + 1, ey + 1)}, ink)
        elif eyes == "strain":
            inn = -sgn
            f.fill({(ex - inn, ey - 1), (ex, ey), (ex + inn, ey + 1), (ex, ey + 2) if False else (ex - inn, ey + 1)}, ink)
    if eyes == "open":
        for sgn in (-1, 1):
            ex = int(cx - .5 + sgn * 2.8)
            f.fill({(ex, ey), (ex, ey + 1), (ex + 1, ey), (ex + 1, ey + 1)}, ink)
            f.put((ex, ey), WHITE)
    # nose + mouth
    ny = int(hy + 1.6)
    f.fill(rect(cx - 1.5, ny, cx + .5, ny), hx(A["nose"]))
    f.put((int(cx - .5), ny + 1), hx(A["nose"]))
    mouth = pose.get("mouth", "smile")
    my = ny + 2
    if mouth == "smile":
        f.fill({(int(cx - 2), my), (int(cx - 1), my + 1), (int(cx), my + 1), (int(cx + 1), my)}, ink)
    elif mouth == "open":
        f.fill(rect(cx - 1.5, my, cx + .5, my + 1), hx("#7a2a2a"))
        f.fill({(int(cx - 1.5), my), (int(cx + .5), my)}, ink)
    else:
        f.fill(rect(cx - 1.5, my + 1, cx + .5, my + 1), ink)
    if eyes in ("open", "blink") and animal != "ape":  # cheeks
        for sgn in (-1, 1):
            f.put((int(cx - .5 + sgn * 4.6), ey + 2), hx("#f08a8a") if animal == "cat" else hx("#e07a6a"))

    # arms (drawn last, on top of torso)
    hands = []
    for sgn, sx, sy, exx, eyy, hxx, hyy in geo:
        arm = capsule(sx, sy, exx, eyy, S["arm"] + 0.3) | capsule(exx, eyy, hxx, hyy, S["arm"])
        if S["bi"] > 0:
            bx, by = sx + (exx - sx) * 0.55, sy + (eyy - sy) * 0.55
            bump = S["bi"] + (0.8 if pose.get("flex") else 0)
            arm |= disc(bx + sgn * 0.4, by, S["arm"] + bump * 0.6)
        f.part(arm, fur, furS, furL, OUTLINE)
        hands.append((hxx, hyy))
    if pose.get("db"):
        for (hxx, hyy) in hands:
            bar = rect(hxx - 3, hyy, hxx + 2, hyy)
            f.fill(bar, GREYS)
            for px_ in (hxx - 4, hxx + 3):
                f.part(rect(px_ - 0.5, hyy - 2, px_ + 0.5, hyy + 2), PLATE, PLATES, None, OUTLINE)
    if pose.get("bar") == "dl":
        barbell(f, barY, pose.get("plates", 1))
    for (hxx, hyy) in hands:
        f.part(disc(hxx, hyy, S["arm"] + 0.4), hx(A["furS"]), None, None, OUTLINE)
    if pose.get("sweat"):
        sx = int(cx + rx + 1)
        f.fill({(sx, int(hy - 6)), (sx, int(hy - 5)), (sx - 1, int(hy - 5)), (sx + 1, int(hy - 5)), (sx, int(hy - 4))},
               hx("#6fb7f0"))
    im = f.image()
    dx = pose.get("shake", 0)
    if dx:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sh.paste(im, (dx, 0))
        im = sh
    return im


PLATE_COLORS = [("#d93b3b", "#a52a2a"), ("#2f6fd6", "#20509e"), ("#f2c230", "#c99a17")]


def barbell(f, y, plates):
    """Olympic bar across the frame with `plates` plates per side (red, blue, yellow from the inside out)."""
    y = int(round(y))
    f.fill(rect(3, y, 44, y), GREYS)
    f.fill(rect(3, y - 1, 44, y - 1), GREY)
    for sgn in (-1, 1):
        for k in range(plates):
            c, cs = PLATE_COLORS[k % 3]
            px_ = (5 + k * 2) if sgn < 0 else (42 - k * 2)
            ry = 4 - k * 0.6
            f.part(rect(px_, y - ry, px_ + 1, y + ry), hx(c), hx(cs), None, OUTLINE)


# ---------- animations ----------
def idle():
    return [dict(up=0), dict(up=1), dict(up=1), dict(up=0)], 260


def blink():
    return [dict(up=0, eyes="blink")], 120


def stretch():
    # arms sweep from down to overhead, hold with happy eyes, then back
    angs = [(12, 12), (70, 80), (125, 150), (156, 162), (158, 164), (125, 150), (70, 80)]
    frames = []
    for i, (u, fo) in enumerate(angs):
        frames.append(dict(up=1 if 2 <= i <= 4 else 0, la=u, ra=u, lf=fo, rf=fo,
                           eyes="happy" if 2 <= i <= 4 else "open", mouth="open" if i == 3 else "smile"))
    return frames, 150


def curl():
    # front view: the hand rises straight up in front of the arm (forearm foreshortened mid-rep)
    seq = [(8, 4, 1.0, "open", "flat"), (8, 0, 0.3, "strain", "flat"), (4, 172, 0.85, "strain", "open"),
           (8, 0, 0.3, "open", "flat")]
    return [dict(la=u, ra=u, lf=fo, rf=fo, fl=fl, db=True, eyes=e, mouth=m, flex=fo > 150, sweat=i >= 2)
            for i, (u, fo, fl, e, m) in enumerate(seq)], 120


def squat():
    # back squat, front view: bar behind the neck, knees out on the way down
    seq = [(0, "open", "flat"), (2, "strain", "flat"), (4, "strain", "open"), (2, "open", "flat")]
    return [dict(crouch=c, la=78, ra=78, lf=168, rf=168, bar="back", eyes=e, mouth=m, sweat=i == 2)
            for i, (c, e, m) in enumerate(seq)], 140


def deadlift():
    seq = [(4, "strain", "flat"), (2, "strain", "open"), (0, "open", "smile"), (2, "open", "flat")]
    return [dict(crouch=c, la=6, ra=6, lf=2, rf=2, bar="dl", eyes=e, mouth=m) for (c, e, m) in seq], 140


def flex():
    # double-biceps pose
    return [dict(la=70, ra=70, lf=120, rf=120, eyes="happy", mouth="smile"),
            dict(la=94, ra=94, lf=176, rf=176, flex=True, eyes="happy", mouth="open"),
            dict(la=94, ra=94, lf=176, rf=176, flex=True, eyes="happy", mouth="open", up=1)], 180


def pr():
    # heavy deadlift with 3 plates a side: grind off the floor, shake, lock out, celebrate
    P = dict(bar="dl", plates=3, la=6, ra=6, lf=2, rf=2)
    seq = [dict(crouch=4, eyes="strain", mouth="flat"), dict(crouch=4, eyes="strain", mouth="open", shake=1),
           dict(crouch=4, eyes="strain", mouth="open", shake=-1, sweat=True),
           dict(crouch=3, eyes="strain", mouth="open", shake=1, sweat=True),
           dict(crouch=2, eyes="strain", mouth="open", shake=-1, sweat=True),
           dict(crouch=1, eyes="strain", mouth="flat", sweat=True),
           dict(crouch=0, eyes="happy", mouth="open"), dict(crouch=0, up=1, eyes="happy", mouth="open")]
    return [dict(P, **q) for q in seq], 160


ACTIONS = [("idle", idle), ("blink", blink), ("stretch", stretch), ("curl", curl), ("squat", squat),
           ("deadlift", deadlift), ("flex", flex), ("pr", pr)]


def build(animal):
    rows, meta, r = [], {}, 0
    for name, fn in ACTIONS:
        poses, ms = fn()
        meta[name] = dict(row=r, frames=len(poses), ms=ms)
        for st in range(len(STAGES)):
            rows.append([draw(animal, st, p) for p in poses])
        r += len(STAGES)
    cols = max(len(x) for x in rows)
    sheet = Image.new("RGBA", (cols * W, len(rows) * H), (0, 0, 0, 0))
    for ri, row in enumerate(rows):
        for ci, im in enumerate(row):
            sheet.paste(im, (ci * W, ri * H))
    sheet.save(os.path.join(OUT, f"{animal}.png"))
    json.dump(dict(size=W, stages=len(STAGES), actions=meta), open(os.path.join(OUT, f"{animal}.json"), "w"), indent=1)
    # review contact sheet on white, scaled
    big = Image.new("RGBA", sheet.size, (255, 255, 255, 255))
    big.alpha_composite(sheet)
    big.resize((sheet.width * SCALE // 2, sheet.height * SCALE // 2), Image.NEAREST).save(
        os.path.join(OUT, f"sheet_{animal}.png"))
    return rows, meta


def on_white(im, s=SCALE):
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB").resize((im.width * s, im.height * s), Image.NEAREST)


def gif(path, frames, durations):
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=durations, loop=0, disposal=2)


def previews(animal, rows, meta):
    # 1) the "life" loop at stage 1: idle x3, blink, idle x2, stretch, idle
    st = 1
    R = lambda a: rows[meta[a]["row"] + st]
    seq, dur = [], []
    def add(a, times=1):
        for _ in range(times):
            for im in R(a):
                seq.append(on_white(im)); dur.append(meta[a]["ms"])
    add("idle", 3); add("blink"); add("idle", 2); add("stretch"); add("idle", 2); add("curl", 3); add("idle", 2)
    gif(os.path.join(OUT, f"preview_{animal}_life.gif"), seq, dur)
    # 2) all four body sizes side by side, breathing + curling
    seq, dur = [], []
    for a, times in (("idle", 3), ("curl", 3), ("idle", 1)):
        for _ in range(times):
            for k in range(meta[a]["frames"]):
                strip = Image.new("RGBA", (W * 4, H), (0, 0, 0, 0))
                for s in range(4):
                    strip.paste(rows[meta[a]["row"] + s][k], (s * W, 0))
                seq.append(on_white(strip, 4)); dur.append(meta[a]["ms"])
    gif(os.path.join(OUT, f"preview_{animal}_sizes.gif"), seq, dur)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for a in (sys.argv[1:] or ["bear"]):
        rows, meta = build(a)
        previews(a, rows, meta)
        print("wrote", a)
