"""Vector silhouette library for the `figures` scene (life, animals, the human body).

Each shape is drawn in unit space (about 1.0 tall, centred on 0,0, facing right)
as a set of sub-paths. The scene renders the sub-paths as ONE merged mask and
fills it with a single shaded gradient, so every figure reads as one clean
silhouette. Optional "detail" paths (stripes, veins, a brain...) are drawn as a
second mask in a darker or custom tone, clipped to the silhouette.

Shape functions: fn(ctx, layer, t) with layer in {"base", "detail"}; t drives
gentle idle motion (wing beats, swaying). Add new shapes to SHAPES.
"""
import math


# ------------------------------------------------------------ primitives
def ellipse(ctx, x, y, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def circle(ctx, x, y, r):
    ctx.new_sub_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)


def capsule(ctx, x1, y1, x2, y2, r):
    a = math.atan2(y2 - y1, x2 - x1)
    ctx.new_sub_path()
    ctx.arc(x2, y2, r, a - math.pi / 2, a + math.pi / 2)
    ctx.arc(x1, y1, r, a + math.pi / 2, a + 3 * math.pi / 2)
    ctx.close_path()


def poly(ctx, pts):
    ctx.new_sub_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


# ------------------------------------------------------------ shapes
def person(ctx, layer, t):
    """Standing human, front view."""
    if layer != "base":
        return
    circle(ctx, 0, -0.405, 0.085)
    capsule(ctx, 0, -0.33, 0, -0.30, 0.035)          # neck
    ctx.new_sub_path()                                # torso
    ctx.move_to(-0.15, -0.27)
    ctx.curve_to(-0.17, -0.10, -0.12, 0.02, -0.105, 0.08)
    ctx.line_to(0.105, 0.08)
    ctx.curve_to(0.12, 0.02, 0.17, -0.10, 0.15, -0.27)
    ctx.curve_to(0.08, -0.31, -0.08, -0.31, -0.15, -0.27)
    ctx.close_path()
    sw = 0.012 * math.sin(t * 1.3)
    capsule(ctx, -0.155, -0.24, -0.20 - sw, 0.05, 0.038)   # arms
    capsule(ctx, 0.155, -0.24, 0.20 + sw, 0.05, 0.038)
    capsule(ctx, -0.055, 0.06, -0.07, 0.46, 0.05)     # legs
    capsule(ctx, 0.055, 0.06, 0.07, 0.46, 0.05)


def head(ctx, layer, t):
    """Human head in profile facing right; detail layer is the brain."""
    if layer == "base":
        ctx.new_sub_path()
        ctx.move_to(-0.05, 0.48)                       # back of neck
        ctx.curve_to(-0.06, 0.32, -0.30, 0.22, -0.30, -0.05)
        ctx.curve_to(-0.30, -0.36, -0.05, -0.48, 0.10, -0.46)
        ctx.curve_to(0.27, -0.44, 0.33, -0.26, 0.31, -0.10)   # forehead
        ctx.curve_to(0.31, -0.06, 0.30, -0.03, 0.33, 0.04)    # brow -> nose
        ctx.line_to(0.37, 0.12)
        ctx.curve_to(0.37, 0.14, 0.33, 0.15, 0.31, 0.15)
        ctx.curve_to(0.32, 0.18, 0.31, 0.21, 0.32, 0.23)      # lips
        ctx.curve_to(0.30, 0.27, 0.27, 0.30, 0.22, 0.31)      # chin
        ctx.curve_to(0.18, 0.32, 0.12, 0.31, 0.10, 0.34)
        ctx.line_to(0.12, 0.48)
        ctx.close_path()
    else:
        ellipse(ctx, 0.0, -0.20, 0.22, 0.155, -0.12)


def bee(ctx, layer, t):
    """Honeybee, side view; detail = abdomen stripes."""
    if layer == "base":
        ellipse(ctx, -0.13, 0.06, 0.25, 0.175, 0.12)            # abdomen
        poly(ctx, [(-0.36, 0.08), (-0.46, 0.13), (-0.35, 0.14)])  # sting
        circle(ctx, 0.13, 0.0, 0.125)                          # thorax
        circle(ctx, 0.30, 0.03, 0.09)                          # head
        capsule(ctx, 0.33, -0.04, 0.42, -0.17, 0.012)          # antenna
        flap = 0.75 + 0.25 * math.sin(t * 9.0)
        ellipse(ctx, 0.0, -0.20, 0.19, 0.085 * flap, -0.45)    # wings
        ellipse(ctx, 0.12, -0.23, 0.15, 0.07 * flap, -0.85)
        for dx in (0.06, 0.14, 0.22):                          # legs
            capsule(ctx, dx, 0.08, dx - 0.04, 0.27, 0.014)
    else:
        ctx.save()
        ellipse(ctx, -0.13, 0.06, 0.25, 0.175, 0.12)
        ctx.clip()
        for x in (-0.25, -0.12, 0.01):
            ctx.rectangle(x, -0.3, 0.055, 0.7)
        ctx.fill()
        ctx.restore()


def butterfly(ctx, layer, t):
    """Butterfly, top view, slow wing beats; detail = wing spots."""
    f = 0.62 + 0.38 * abs(math.cos(t * 2.4))
    if layer == "base":
        capsule(ctx, 0, -0.22, 0, 0.24, 0.032)
        circle(ctx, 0, -0.25, 0.045)
        capsule(ctx, -0.01, -0.28, -0.09, -0.44, 0.01)
        capsule(ctx, 0.01, -0.28, 0.09, -0.44, 0.01)
        for s in (-1, 1):
            ctx.save()
            ctx.scale(f, 1)
            ellipse(ctx, s * 0.25, -0.10, 0.25, 0.19, s * -0.45)
            ellipse(ctx, s * 0.17, 0.16, 0.16, 0.15, s * 0.5)
            ctx.restore()
    else:
        for s in (-1, 1):
            ctx.save()
            ctx.scale(f, 1)
            circle(ctx, s * 0.30, -0.14, 0.06)
            circle(ctx, s * 0.19, 0.18, 0.04)
            ctx.restore()


def beetle(ctx, layer, t):
    """Beetle, top view; detail = wing-case seam."""
    if layer == "base":
        ellipse(ctx, 0, 0.10, 0.22, 0.30)
        ellipse(ctx, 0, -0.22, 0.15, 0.09)
        circle(ctx, 0, -0.33, 0.07)
        for s in (-1, 1):
            capsule(ctx, s * 0.03, -0.38, s * 0.12, -0.49, 0.012)
            for (y0, x1, y1) in ((-0.16, 0.32, -0.28), (0.0, 0.34, 0.02), (0.14, 0.31, 0.34)):
                capsule(ctx, s * 0.12, y0, s * x1, y1, 0.016)
    else:
        capsule(ctx, 0, -0.14, 0, 0.38, 0.009)


def flower(ctx, layer, t):
    """Flower on a stem; detail = flower centre."""
    sway = 0.03 * math.sin(t * 1.1)
    cx, cy = sway, -0.22
    if layer == "base":
        ctx.new_sub_path()
        ctx.move_to(-0.02, 0.5)
        ctx.curve_to(-0.02, 0.2, cx - 0.02, 0.0, cx - 0.02, cy)
        ctx.line_to(cx + 0.02, cy)
        ctx.curve_to(cx + 0.02, 0.0, 0.02, 0.2, 0.02, 0.5)
        ctx.close_path()
        ellipse(ctx, 0.10, 0.22, 0.10, 0.04, -0.5)
        for k in range(6):
            a = k * math.pi / 3 + t * 0.15
            ellipse(ctx, cx + 0.12 * math.cos(a), cy + 0.12 * math.sin(a), 0.11, 0.065, a)
    else:
        circle(ctx, cx, cy, 0.075)


def leaf(ctx, layer, t):
    """Single leaf, tip up; detail = midrib and veins."""
    if layer == "base":
        ctx.new_sub_path()
        ctx.move_to(0, -0.48)
        ctx.curve_to(0.30, -0.30, 0.30, 0.18, 0, 0.36)
        ctx.curve_to(-0.30, 0.18, -0.30, -0.30, 0, -0.48)
        ctx.close_path()
        capsule(ctx, 0, 0.30, 0.02, 0.49, 0.018)
    else:
        capsule(ctx, 0, -0.40, 0, 0.34, 0.009)
        for k in range(4):
            y = -0.22 + k * 0.13
            capsule(ctx, 0, y + 0.07, 0.15 - k * 0.01, y - 0.02, 0.006)
            capsule(ctx, 0, y + 0.07, -0.15 + k * 0.01, y - 0.02, 0.006)


def bird(ctx, layer, t):
    """Small bird in flight, side view, wing beats."""
    if layer != "base":
        return
    w = math.sin(t * 4.0)
    ellipse(ctx, 0, 0.05, 0.26, 0.085, -0.05)
    circle(ctx, 0.25, 0.0, 0.07)
    poly(ctx, [(0.30, -0.025), (0.42, 0.01), (0.30, 0.03)])
    poly(ctx, [(-0.20, 0.03), (-0.46, -0.04), (-0.44, 0.10), (-0.20, 0.09)])
    tip_y = -0.40 * w
    ctx.new_sub_path()
    ctx.move_to(-0.10, 0.02)
    ctx.curve_to(-0.10, tip_y * 0.5, -0.20, tip_y, -0.24, tip_y - 0.02)
    ctx.curve_to(-0.05, tip_y * 0.8, 0.08, tip_y * 0.4, 0.12, 0.02)
    ctx.close_path()


def bat(ctx, layer, t):
    """Bat in flight, front view, wings spread with a scalloped trailing edge; slow wing beats.
    detail = ears' inner tone and wing finger bones."""
    w = math.sin(t * 3.2)
    lift = -0.10 * w  # wingtips rise and fall
    if layer == "detail":
        for sgn in (-1, 1):
            for fx, fy in ((0.40, 0.20), (0.33, 0.05), (0.50, -0.02)):
                capsule(ctx, sgn * 0.20, -0.12 + lift * 0.6, sgn * fx * 0.97, fy + lift * (0.7 if fy > 0 else 1.0), 0.008)
        return
    # body and head
    ellipse(ctx, 0, 0.04, 0.075, 0.17)
    circle(ctx, 0, -0.16, 0.07)
    poly(ctx, [(-0.06, -0.19), (-0.085, -0.31), (-0.02, -0.21)])
    poly(ctx, [(0.06, -0.19), (0.085, -0.31), (0.02, -0.21)])
    # one wing per side: leading edge up to the wrist, out to the tip, scalloped back to the body
    for sgn in (-1, 1):
        ctx.new_sub_path()
        ctx.move_to(sgn * 0.05, -0.08)
        ctx.curve_to(sgn * 0.12, -0.16 + lift * 0.3, sgn * 0.17, -0.14 + lift * 0.5, sgn * 0.20, -0.12 + lift * 0.6)
        ctx.curve_to(sgn * 0.32, -0.10 + lift * 0.8, sgn * 0.42, -0.06 + lift, sgn * 0.50, -0.02 + lift)
        # scallops between finger tips
        ctx.curve_to(sgn * 0.44, 0.06 + lift * 0.9, sgn * 0.42, 0.14 + lift * 0.8, sgn * 0.40, 0.20 + lift * 0.7)
        ctx.curve_to(sgn * 0.36, 0.12 + lift * 0.6, sgn * 0.34, 0.09 + lift * 0.5, sgn * 0.33, 0.05 + lift * 0.5)
        ctx.curve_to(sgn * 0.27, 0.10 + lift * 0.4, sgn * 0.22, 0.16 + lift * 0.3, sgn * 0.16, 0.20)
        ctx.curve_to(sgn * 0.12, 0.14, sgn * 0.08, 0.14, sgn * 0.05, 0.16)
        ctx.close_path()


def dolphin(ctx, layer, t):
    """Dolphin, side view."""
    if layer != "base":
        return
    ctx.new_sub_path()
    ctx.move_to(0.49, 0.035)                                    # beak tip
    ctx.curve_to(0.45, 0.01, 0.40, 0.005, 0.36, 0.0)            # top of beak
    ctx.curve_to(0.35, -0.08, 0.30, -0.14, 0.18, -0.15)         # rounded melon
    ctx.curve_to(0.02, -0.16, -0.20, -0.12, -0.36, -0.02)       # back -> tail stock
    ctx.line_to(-0.38, 0.01)
    ctx.curve_to(-0.22, 0.06, -0.05, 0.11, 0.12, 0.10)          # belly
    ctx.curve_to(0.28, 0.09, 0.40, 0.06, 0.49, 0.045)           # jaw
    ctx.close_path()
    ctx.new_sub_path()                                          # falcate dorsal fin
    ctx.move_to(0.08, -0.13)
    ctx.curve_to(0.02, -0.22, -0.04, -0.28, -0.12, -0.30)
    ctx.curve_to(-0.08, -0.24, -0.08, -0.17, -0.15, -0.09)
    ctx.close_path()
    ctx.new_sub_path()                                          # swept-back flipper
    ctx.move_to(0.16, 0.08)
    ctx.curve_to(0.12, 0.14, 0.06, 0.19, 0.0, 0.21)
    ctx.curve_to(0.04, 0.15, 0.06, 0.10, 0.06, 0.09)
    ctx.close_path()
    k = 0.03 * math.sin(t * 2.0)
    poly(ctx, [(-0.35, -0.02), (-0.47, -0.08 + k), (-0.50, -0.06 + k), (-0.45, 0.005 + k),
               (-0.50, 0.07 + k), (-0.47, 0.09 + k), (-0.35, 0.03)])  # tail flukes


def sea_slug(ctx, layer, t):
    """Leaf-shaped sea slug (like Elysia), side/top blend; detail = veins."""
    if layer == "base":
        ctx.new_sub_path()
        ctx.move_to(0.30, 0.0)
        ctx.curve_to(0.15, -0.30, -0.35, -0.25, -0.45, 0.02)
        ctx.curve_to(-0.35, 0.22, 0.15, 0.28, 0.30, 0.0)
        ctx.close_path()
        capsule(ctx, 0.20, 0.0, 0.36, -0.02, 0.06)                # head
        capsule(ctx, 0.36, -0.04, 0.44, -0.16, 0.018)             # rhinophores
        capsule(ctx, 0.36, -0.02, 0.47, -0.10, 0.018)
    else:
        capsule(ctx, 0.22, 0.0, -0.38, 0.02, 0.008)
        for k in range(5):
            x = 0.12 - k * 0.11
            capsule(ctx, x, 0.0, x - 0.08, -0.15 + 0.01 * k, 0.005)
            capsule(ctx, x, 0.01, x - 0.08, 0.16 - 0.01 * k, 0.005)


def sun(ctx, layer, t):
    """Sun disc with slowly turning rays."""
    if layer != "base":
        return
    circle(ctx, 0, 0, 0.27)
    for k in range(12):
        a = k * math.pi / 6 + t * 0.12
        ca, sa = math.cos(a), math.sin(a)
        c2, s2 = math.cos(a + 0.11), math.sin(a + 0.11)
        c3, s3 = math.cos(a - 0.11), math.sin(a - 0.11)
        poly(ctx, [(0.31 * c3, 0.31 * s3), (0.48 * ca, 0.48 * sa), (0.31 * c2, 0.31 * s2)])


def tardigrade(ctx, layer, t):
    """Tardigrade (water bear), side view facing right: plump segmented body, round head,
    four pairs of stubby clawed legs that slowly paddle. detail = segment folds and eye."""
    if layer == "detail":
        for x in (-0.24, -0.06, 0.12):
            capsule(ctx, x, -0.15, x + 0.01, 0.06, 0.010)
        circle(ctx, 0.43, -0.07, 0.018)
        return
    ctx.new_sub_path()                                   # body + head as one smooth outline
    ctx.move_to(-0.44, 0.02)
    ctx.curve_to(-0.46, -0.12, -0.36, -0.20, -0.24, -0.20)
    ctx.curve_to(-0.18, -0.23, -0.10, -0.23, -0.06, -0.21)
    ctx.curve_to(0.00, -0.24, 0.08, -0.24, 0.12, -0.21)
    ctx.curve_to(0.20, -0.22, 0.30, -0.19, 0.38, -0.13)
    ctx.curve_to(0.48, -0.08, 0.52, 0.02, 0.47, 0.08)    # rounded snout
    ctx.curve_to(0.40, 0.13, 0.30, 0.12, 0.20, 0.12)
    ctx.curve_to(0.05, 0.14, -0.15, 0.14, -0.30, 0.12)
    ctx.curve_to(-0.40, 0.11, -0.44, 0.08, -0.44, 0.02)
    ctx.close_path()
    for i, x in enumerate((-0.34, -0.14, 0.06, 0.26)):   # stubby legs with tiny claws
        sw = 0.025 * math.sin(t * 2.4 + i * 1.3)
        capsule(ctx, x, 0.08, x + sw, 0.22, 0.045)
        fx, fy = x + sw, 0.25
        poly(ctx, [(fx - 0.04, fy - 0.02), (fx + 0.05, fy + 0.03), (fx + 0.035, fy - 0.01)])
        poly(ctx, [(fx - 0.04, fy - 0.02), (fx - 0.06, fy + 0.04), (fx - 0.005, fy)])


def tardigrade_tun(ctx, layer, t):
    """Dried, curled-up tardigrade ("tun"): a wrinkled barrel with legs pulled in. detail = folds."""
    if layer == "detail":
        for y in (-0.10, 0.0, 0.10):
            capsule(ctx, -0.22, y, 0.22, y + 0.01, 0.010)
        return
    ctx.new_sub_path()
    ctx.move_to(-0.30, 0.0)
    ctx.curve_to(-0.30, -0.16, -0.18, -0.20, 0.0, -0.20)
    ctx.curve_to(0.18, -0.20, 0.30, -0.16, 0.30, 0.0)
    ctx.curve_to(0.30, 0.16, 0.18, 0.20, 0.0, 0.20)
    ctx.curve_to(-0.18, 0.20, -0.30, 0.16, -0.30, 0.0)
    ctx.close_path()



def _axolotl(ctx, layer, t, stub=None):
    """Axolotl seen from above, head up: broad head, three feathery gill stalks per side,
    slim body, four splayed legs with fingers, long finned tail that sways.
    stub = index of a leg (0 front-left, 1 front-right, 2 hind-left, 3 hind-right) drawn
    as a short stump, for regeneration stories."""
    sway = 0.035 * math.sin(t * 1.6)
    legs = [(-1, -0.13), (1, -0.13), (-1, 0.10), (1, 0.10)]
    if layer == "detail":
        circle(ctx, -0.075, -0.36, 0.016)
        circle(ctx, 0.075, -0.36, 0.016)
        for sgn in (-1, 1):                       # gill fringes
            for k, ang in enumerate((-0.9, -0.35, 0.2)):
                g = 0.04 * math.sin(t * 2.0 + k)
                bx, by = sgn * 0.12, -0.30
                ex, ey = bx + sgn * 0.17 * math.cos(ang), by + 0.17 * math.sin(ang) + g
                for f in (0.35, 0.6, 0.85):
                    fx, fy = bx + (ex - bx) * f, by + (ey - by) * f
                    capsule(ctx, fx, fy, fx + sgn * 0.03, fy - 0.035, 0.007)
        return
    ellipse(ctx, 0, -0.31, 0.135, 0.105)          # head
    ellipse(ctx, 0, -0.04, 0.085, 0.23)            # body
    for sgn in (-1, 1):                            # gill stalks
        for k, ang in enumerate((-0.9, -0.35, 0.2)):
            g = 0.04 * math.sin(t * 2.0 + k)
            bx, by = sgn * 0.12, -0.30
            capsule(ctx, bx, by, bx + sgn * 0.17 * math.cos(ang), by + 0.17 * math.sin(ang) + g, 0.018)
    ctx.new_sub_path()                             # tail with fin, tapering to a point
    ctx.move_to(-0.06, 0.12)
    ctx.curve_to(-0.09, 0.26, -0.05 + sway, 0.40, sway * 1.6, 0.52)
    ctx.curve_to(0.05 + sway, 0.40, 0.09, 0.26, 0.06, 0.12)
    ctx.close_path()
    for i, (sgn, y) in enumerate(legs):
        dy = 0.06 if y > 0 else -0.02
        if i == stub:
            capsule(ctx, sgn * 0.06, y, sgn * 0.11, y + dy * 0.4, 0.03)
            continue
        kx, ky = sgn * 0.19, y + dy
        capsule(ctx, sgn * 0.06, y, kx, ky, 0.026)
        for j, a in enumerate((-0.7, -0.2, 0.3, 0.8)):
            capsule(ctx, kx, ky, kx + sgn * 0.05 * math.cos(a), ky + 0.05 * math.sin(a), 0.011)


def axolotl(ctx, layer, t):
    """Axolotl, top view, head up (see _axolotl)."""
    _axolotl(ctx, layer, t)


def axolotl_stub(ctx, layer, t):
    """Axolotl with its front-right leg missing (a short stump), for regrowth scenes."""
    _axolotl(ctx, layer, t, stub=1)

def sperm_whale(ctx, layer, t):
    """Sperm whale, side view: huge blunt box-shaped head, narrow underslung jaw, flukes."""
    if layer != "base":
        return
    ctx.new_sub_path()
    ctx.move_to(0.47, -0.10)                                    # top front of the head
    ctx.curve_to(0.50, -0.08, 0.50, 0.00, 0.47, 0.03)           # blunt square snout
    ctx.curve_to(0.40, 0.05, 0.30, 0.06, 0.18, 0.08)            # underside of the head
    ctx.curve_to(0.02, 0.10, -0.16, 0.08, -0.30, 0.03)          # belly -> tail stock
    ctx.line_to(-0.36, 0.015)
    ctx.line_to(-0.36, -0.015)
    ctx.curve_to(-0.26, -0.03, -0.18, -0.05, -0.12, -0.07)      # knuckles toward the hump
    ctx.curve_to(-0.10, -0.10, -0.07, -0.10, -0.05, -0.085)     # low dorsal hump
    ctx.curve_to(0.10, -0.11, 0.30, -0.12, 0.47, -0.10)         # long flat back of the head
    ctx.close_path()
    capsule(ctx, 0.43, 0.045, 0.14, 0.075, 0.012)               # narrow lower jaw
    ctx.new_sub_path()                                          # small paddle flipper
    ctx.move_to(0.20, 0.07)
    ctx.curve_to(0.17, 0.11, 0.13, 0.13, 0.10, 0.13)
    ctx.curve_to(0.12, 0.10, 0.14, 0.08, 0.15, 0.075)
    ctx.close_path()
    k = 0.03 * math.sin(t * 1.4)
    poly(ctx, [(-0.34, -0.012), (-0.45, -0.07 + k), (-0.49, -0.06 + k), (-0.44, 0.0 + k),
               (-0.49, 0.06 + k), (-0.45, 0.07 + k), (-0.34, 0.012)])  # tail flukes


def bear(ctx, layer, t):
    """Brown bear, side view, standing on all fours with a shoulder hump."""
    if layer != "base":
        return
    ctx.new_sub_path()
    ctx.move_to(-0.40, 0.02)                                    # rump
    ctx.curve_to(-0.42, -0.12, -0.32, -0.20, -0.16, -0.20)      # back
    ctx.curve_to(-0.02, -0.21, 0.08, -0.26, 0.16, -0.22)        # shoulder hump
    ctx.curve_to(0.22, -0.20, 0.26, -0.16, 0.30, -0.14)         # neck to forehead
    ctx.curve_to(0.34, -0.15, 0.38, -0.13, 0.41, -0.10)         # brow
    ctx.curve_to(0.45, -0.09, 0.49, -0.08, 0.50, -0.05)         # snout top
    ctx.curve_to(0.50, -0.02, 0.46, -0.01, 0.42, -0.01)         # nose and mouth
    ctx.curve_to(0.36, 0.00, 0.30, 0.02, 0.24, 0.06)            # jaw -> chest
    ctx.curve_to(0.10, 0.12, -0.20, 0.12, -0.40, 0.02)          # belly
    ctx.close_path()
    circle(ctx, 0.31, -0.155, 0.03)                             # round ear
    s = 0.012 * math.sin(t * 1.2)
    capsule(ctx, 0.17, 0.02, 0.19 + s, 0.25, 0.055)             # front legs
    capsule(ctx, 0.07, 0.04, 0.06 - s, 0.25, 0.05)
    capsule(ctx, -0.27, 0.0, -0.25 - s, 0.25, 0.06)             # hind legs
    capsule(ctx, -0.36, 0.0, -0.36 + s, 0.25, 0.055)


def hippo(ctx, layer, t):
    """Hippopotamus, side view: barrel body, broad muzzle, short legs."""
    if layer != "base":
        return
    ctx.new_sub_path()
    ctx.move_to(-0.44, 0.02)                                    # rump
    ctx.curve_to(-0.46, -0.12, -0.34, -0.17, -0.18, -0.17)      # back
    ctx.curve_to(0.00, -0.17, 0.14, -0.15, 0.22, -0.12)         # withers to neck
    ctx.curve_to(0.28, -0.16, 0.33, -0.17, 0.37, -0.15)         # top of the head
    ctx.curve_to(0.42, -0.13, 0.48, -0.12, 0.50, -0.08)         # nose
    ctx.curve_to(0.52, -0.02, 0.50, 0.04, 0.44, 0.05)           # broad muzzle
    ctx.curve_to(0.36, 0.07, 0.28, 0.06, 0.22, 0.08)            # jaw -> chest
    ctx.curve_to(0.05, 0.15, -0.25, 0.15, -0.44, 0.02)          # heavy belly
    ctx.close_path()
    circle(ctx, 0.30, -0.165, 0.022)                            # small ear
    capsule(ctx, 0.12, 0.06, 0.12, 0.22, 0.05)                  # stubby legs
    capsule(ctx, 0.00, 0.08, 0.00, 0.22, 0.05)
    capsule(ctx, -0.26, 0.06, -0.26, 0.22, 0.055)
    capsule(ctx, -0.37, 0.04, -0.37, 0.22, 0.05)


def raindrop(ctx, layer, t):
    """Single raindrop, point up; detail = small highlight."""
    if layer == "base":
        ctx.new_sub_path()
        ctx.move_to(0.0, -0.50)
        ctx.curve_to(0.06, -0.30, 0.30, -0.08, 0.30, 0.16)
        ctx.curve_to(0.30, 0.36, 0.16, 0.48, 0.0, 0.48)
        ctx.curve_to(-0.16, 0.48, -0.30, 0.36, -0.30, 0.16)
        ctx.curve_to(-0.30, -0.08, -0.06, -0.30, 0.0, -0.50)
        ctx.close_path()
    else:
        ellipse(ctx, -0.13, 0.14, 0.05, 0.11, 0.35)


def dinosaur(ctx, layer, t):
    """Early bipedal dinosaur (Late Triassic style), side view facing right:
    long counterbalancing tail, S-curved neck, small arms, two strong legs."""
    if layer != "base":
        return
    sw = 0.015 * math.sin(t * 1.3)                               # gentle tail sway
    ctx.new_sub_path()
    ctx.move_to(-0.50, -0.02 + sw)                              # tail tip
    ctx.curve_to(-0.36, -0.08, -0.20, -0.14, -0.06, -0.14)      # tail top -> hips
    ctx.curve_to(0.06, -0.15, 0.14, -0.14, 0.20, -0.20)         # back -> neck base
    ctx.curve_to(0.24, -0.26, 0.26, -0.33, 0.30, -0.36)         # neck front-top
    ctx.curve_to(0.34, -0.39, 0.42, -0.39, 0.48, -0.36)         # skull top
    ctx.curve_to(0.51, -0.34, 0.51, -0.31, 0.47, -0.30)         # snout
    ctx.curve_to(0.42, -0.29, 0.37, -0.30, 0.34, -0.28)         # jaw
    ctx.curve_to(0.31, -0.24, 0.30, -0.16, 0.24, -0.08)         # throat -> chest
    ctx.curve_to(0.18, -0.02, 0.06, 0.02, -0.04, 0.0)           # belly
    ctx.curve_to(-0.18, -0.01, -0.34, 0.0, -0.50, -0.02 + sw)   # tail underside
    ctx.close_path()
    capsule(ctx, 0.20, -0.08, 0.27, -0.02, 0.018)                # small arm
    capsule(ctx, -0.02, -0.06, 0.02, 0.14, 0.05)                 # thigh (near)
    capsule(ctx, 0.02, 0.14, -0.01, 0.30, 0.028)                 # shin
    capsule(ctx, -0.01, 0.30, 0.07, 0.31, 0.02)                  # foot
    capsule(ctx, -0.08, -0.06, -0.10, 0.12, 0.045)               # thigh (far)
    capsule(ctx, -0.10, 0.12, -0.14, 0.29, 0.026)
    capsule(ctx, -0.14, 0.29, -0.06, 0.31, 0.02)



def elephant(ctx, layer, t):
    """African elephant, side view: domed back, big head, hanging trunk, pillar legs.
    detail = the large ear flap (gently fanning)."""
    if layer == "base":
        ctx.new_sub_path()
        ctx.move_to(-0.44, 0.06)                                    # rump
        ctx.curve_to(-0.47, -0.10, -0.38, -0.24, -0.20, -0.26)      # back
        ctx.curve_to(-0.04, -0.28, 0.12, -0.26, 0.20, -0.22)        # shoulders
        ctx.curve_to(0.26, -0.32, 0.38, -0.34, 0.44, -0.26)         # domed head
        ctx.curve_to(0.48, -0.20, 0.48, -0.12, 0.46, -0.06)         # forehead
        sw = 0.02 * math.sin(t * 0.9)
        ctx.curve_to(0.47, 0.06, 0.50 + sw, 0.18, 0.49 + sw, 0.30)  # trunk front
        ctx.curve_to(0.49 + sw, 0.33, 0.44 + sw, 0.33, 0.44 + sw, 0.30)  # trunk tip
        ctx.curve_to(0.43 + sw, 0.18, 0.41, 0.08, 0.38, 0.02)       # trunk back
        ctx.curve_to(0.34, 0.03, 0.30, 0.06, 0.26, 0.10)            # jaw -> chest
        ctx.curve_to(0.10, 0.16, -0.24, 0.16, -0.44, 0.06)          # belly
        ctx.close_path()
        s = 0.01 * math.sin(t * 1.0)
        capsule(ctx, 0.20, 0.06, 0.20 + s, 0.40, 0.065)             # front legs
        capsule(ctx, 0.07, 0.08, 0.07 - s, 0.40, 0.06)
        capsule(ctx, -0.25, 0.04, -0.25 - s, 0.40, 0.07)            # hind legs
        capsule(ctx, -0.37, 0.02, -0.37 + s, 0.40, 0.065)
        capsule(ctx, -0.44, -0.02, -0.49, 0.16, 0.012)              # tail
    else:
        f = 0.015 * math.sin(t * 1.4)
        ctx.new_sub_path()                                          # ear flap
        ctx.move_to(0.30, -0.24)
        ctx.curve_to(0.20 - f, -0.27, 0.12 - f, -0.18, 0.13 - f, -0.06)
        ctx.curve_to(0.14 - f, 0.04, 0.22, 0.10, 0.28, 0.05)
        ctx.curve_to(0.31, 0.00, 0.31, -0.12, 0.30, -0.24)
        ctx.close_path()


def pine(ctx, layer, t):
    """Conifer (pine/spruce): three stacked tiers on a short trunk. detail = cones."""
    sway = 0.01 * math.sin(t * 0.8)
    if layer == "base":
        capsule(ctx, 0.0, 0.30, 0.0, 0.48, 0.035)                   # trunk
        for (top, bot, half) in ((-0.50, -0.12, 0.17), (-0.30, 0.10, 0.24), (-0.08, 0.32, 0.31)):
            poly(ctx, [(sway, top), (half + sway * 0.5, bot), (-half + sway * 0.5, bot)])
    else:
        for (x, y) in ((-0.10, 0.22), (0.12, 0.25), (0.06, 0.0), (-0.08, -0.02)):
            ellipse(ctx, x, y, 0.022, 0.035)


def bolt(ctx, layer, t):
    """Lightning bolt: a single jagged zig-zag, point down."""
    if layer != "base":
        return
    poly(ctx, [(0.10, -0.50), (-0.20, 0.04), (-0.02, 0.04), (-0.12, 0.50),
               (0.22, -0.08), (0.04, -0.08), (0.18, -0.50)])


def geyser(ctx, layer, t):
    """Icy geyser plume rising from a crack in a flat ice surface: a narrow jet that fans out
    steadily into a soft, scalloped spray, swaying slowly with t. detail = streaks in the jet."""
    sway = 0.03 * math.sin(t * 0.9)
    puff = 0.02 * math.sin(t * 1.7)
    if layer == "base":
        ctx.move_to(-0.03, 0.42)
        ctx.curve_to(-0.05, 0.20, -0.12 + sway, -0.05, -0.30 + sway - puff, -0.38)
        ctx.curve_to(-0.26 + sway, -0.47, -0.17 + sway, -0.50 - puff, -0.10 + sway, -0.47)
        ctx.curve_to(-0.04 + sway, -0.53, 0.05 + sway, -0.53 - puff, 0.11 + sway, -0.48)
        ctx.curve_to(0.18 + sway, -0.51, 0.27 + sway, -0.47 + puff, 0.30 + sway + puff, -0.38)
        ctx.curve_to(0.12 + sway, -0.05, 0.05, 0.20, 0.03, 0.42)
        ctx.close_path()
        ctx.new_sub_path()
        ctx.move_to(-0.46, 0.42)
        ctx.curve_to(-0.20, 0.38, 0.20, 0.38, 0.46, 0.42)
        ctx.line_to(0.46, 0.50)
        ctx.line_to(-0.46, 0.50)
        ctx.close_path()
    elif layer == "detail":
        for dx in (-0.05, 0.0, 0.05):
            ctx.move_to(dx * 0.3 - 0.006, 0.38)
            ctx.curve_to(dx * 0.6, 0.1, dx * 1.6 + sway, -0.15, dx * 2.4 + sway - 0.008, -0.32)
            ctx.line_to(dx * 2.4 + sway + 0.008, -0.32)
            ctx.curve_to(dx * 1.6 + sway + 0.01, -0.15, dx * 0.6 + 0.01, 0.1, dx * 0.3 + 0.006, 0.38)
            ctx.close_path()
            ctx.new_sub_path()


def sign(ctx, layer, t):
    """Road sign: a plain octagon (no lettering) on a thin post. detail = inner border ring."""
    def octo(r, cy):
        pts = [(r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4))
               for k in range(8)]
        poly(ctx, pts)
    if layer == "base":
        octo(0.25, -0.24)
        ctx.new_sub_path()
        ctx.rectangle(-0.025, -0.02, 0.05, 0.52)
    elif layer == "detail":  # thin border ring, one quad per side (sub-paths are filled separately)
        for k in range(8):
            a0, a1 = math.pi / 8 + k * math.pi / 4, math.pi / 8 + (k + 1) * math.pi / 4
            poly(ctx, [(0.22 * math.cos(a0), -0.24 + 0.22 * math.sin(a0)), (0.22 * math.cos(a1), -0.24 + 0.22 * math.sin(a1)),
                       (0.20 * math.cos(a1), -0.24 + 0.20 * math.sin(a1)), (0.20 * math.cos(a0), -0.24 + 0.20 * math.sin(a0))])



def cat(ctx, layer, t):
    """Domestic cat sitting upright, side view facing right, tail curled at its feet;
    detail = the eye."""
    if layer == "base":
        ctx.new_sub_path()
        ctx.move_to(-0.20, 0.46)                                    # base of rump
        ctx.curve_to(-0.32, 0.40, -0.30, 0.16, -0.20, 0.00)         # haunch
        ctx.curve_to(-0.12, -0.12, -0.02, -0.18, 0.04, -0.20)       # back to neck
        ctx.curve_to(0.10, -0.12, 0.14, 0.04, 0.12, 0.20)           # chest
        ctx.curve_to(0.11, 0.32, 0.14, 0.42, 0.16, 0.46)            # front leg
        ctx.close_path()
        circle(ctx, 0.10, -0.25, 0.13)                              # head
        ellipse(ctx, 0.19, -0.215, 0.055, 0.045)                      # muzzle
        poly(ctx, [(0.00, -0.30), (0.02, -0.48), (0.10, -0.36)])    # back ear
        poly(ctx, [(0.10, -0.37), (0.17, -0.50), (0.20, -0.32)])    # front ear
        sw = 0.02 * math.sin(t * 1.3)
        ctx.new_sub_path()                                          # tail along the ground
        ctx.move_to(-0.22, 0.40)
        ctx.curve_to(-0.34, 0.46, -0.10, 0.49 + sw, 0.12, 0.44 + sw)
        ctx.curve_to(0.17, 0.42 + sw, 0.18, 0.47 + sw, 0.12, 0.48 + sw)
        ctx.curve_to(-0.10, 0.54, -0.40, 0.52, -0.22, 0.40)
        ctx.close_path()
    else:
        ellipse(ctx, 0.155, -0.27, 0.028, 0.018, -0.2)


def _almond(ctx, w, h):
    ctx.new_sub_path()
    ctx.move_to(-w, 0)
    ctx.curve_to(-w * 0.5, -h * 1.33, w * 0.5, -h * 1.33, w, 0)
    ctx.curve_to(w * 0.5, h * 1.33, -w * 0.5, h * 1.33, -w, 0)
    ctx.close_path()


def cat_eye(ctx, layer, t):
    """Close-up cat eye (almond iris) in bright light; detail = narrow slit pupil."""
    if layer == "base":
        _almond(ctx, 0.50, 0.30)
    else:
        ellipse(ctx, 0.0, 0.0, 0.035, 0.30)


def cat_eye_wide(ctx, layer, t):
    """Close-up cat eye in the dark; detail = fully dilated round pupil."""
    if layer == "base":
        _almond(ctx, 0.50, 0.30)
    else:
        ellipse(ctx, 0.0, 0.0, 0.25, 0.29)

SHAPES = {
    "person": person, "head": head, "bee": bee, "butterfly": butterfly, "beetle": beetle,
    "flower": flower, "leaf": leaf, "bird": bird, "dolphin": dolphin, "sea_slug": sea_slug,
    "sun": sun, "axolotl": axolotl, "axolotl_stub": axolotl_stub, "bat": bat, "tardigrade": tardigrade, "tardigrade_tun": tardigrade_tun,
    "sperm_whale": sperm_whale, "cat": cat, "cat_eye": cat_eye, "cat_eye_wide": cat_eye_wide, "bear": bear, "hippo": hippo,
    "raindrop": raindrop, "elephant": elephant, "pine": pine, "bolt": bolt, "dinosaur": dinosaur, "geyser": geyser, "sign": sign,
}
