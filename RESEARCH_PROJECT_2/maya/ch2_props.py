"""MARROW Chapter 2: the story props and creatures, first pass (2026-11-24).

exec'd by make_lakebed.py (uses its helpers: rsoft, rbevel, frustum, sphere, tube, light, keep,
bed_z, path_x, floor_z, make_prop ...). Positions are Unreal cm.

Set pieces (combined into set_lakebed):
  handbag()        Eileen's brown leather shoulder bag, half sunk in the silt (clue: bag)
  research_case()  the 1974 researchers' aluminium instrument case, lid open, a fallen tripod,
                   sample jars (clue: log_1974 lies in the case)
  watch()          Freedman's wristwatch on a flat rock (clue: watch)
  coat()           Eileen's long wool coat spread on the basin floor (clue: last_page lies on it)
Props (own meshes, placed by unreal/lakebed_level.py with their own materials):
  lb_figure        the red-lit figure in a long wool coat (Eileen's silhouette): the lure
  lb_hunter        the red-lure hunter: a long eel-like body, jaws, a stalk with a red bulb
  lb_breather      the huge thing asleep in the basin, mostly buried, ribbed, with a lure stalk
"""

CH2_MATS = {
    "bag_leather_mat": (0.16, 0.08, 0.04), "bag_strap_mat": (0.12, 0.06, 0.03), "brass_dull_mat": (0.3, 0.24, 0.1),
    "case_alu_mat": (0.2, 0.21, 0.2), "case_foam_mat": (0.04, 0.04, 0.04), "case_rust_mat": (0.22, 0.12, 0.06),
    "seeglass_jar_mat": (0.3, 0.38, 0.32), "watch_steel_mat": (0.35, 0.35, 0.33), "watch_face_mat": (0.6, 0.58, 0.5),
    "watch_strap_mat": (0.1, 0.07, 0.05), "coat_wool_mat": (0.08, 0.06, 0.04), "coat_lining_mat": (0.1, 0.03, 0.03),
    "figure_mat": (0.01, 0.01, 0.01), "hunter_skin_mat": (0.045, 0.05, 0.045), "hunter_belly_mat": (0.13, 0.12, 0.1),
    "hunter_teeth_mat": (0.62, 0.62, 0.56), "hunter_eye_mat": (0.42, 0.46, 0.44),
    "hunter_mouth_mat": (0.02, 0.006, 0.006), "hunter_fin_mat": (0.035, 0.04, 0.035), "hunter_photo_mat": (0.6, 0.05, 0.03), "hunter_lure_mat": (1.0, 0.06, 0.02),
    "breather_lure_mat": (1.0, 0.06, 0.02),
    "breather_skin_mat": (0.06, 0.07, 0.06), "breather_rib_mat": (0.03, 0.035, 0.03),
    # second pass (2026-12-01): props built like the real thing
    "glasses_frame_mat": (0.05, 0.04, 0.03), "key_tag_mat": (0.04, 0.22, 0.08), "case_rim_mat": (0.24, 0.25, 0.24),
    "case_slot_mat": (0.01, 0.01, 0.01), "tripod_wood_mat": (0.2, 0.13, 0.06), "jar_label_mat": (0.36, 0.33, 0.24),
    "watch_hand_mat": (0.03, 0.03, 0.03), "watch_glass_mat": (0.25, 0.3, 0.28), "coat_button_mat": (0.06, 0.04, 0.03),
    "breather_plate_mat": (0.05, 0.055, 0.045), "breather_gill_mat": (0.012, 0.01, 0.01),
}

CLUE_SPOTS = {}      # clue id -> (x, y, z, yaw): where unreal/place_clues2.py puts the page/object


def _lantern_side(i, dx, dy):
    """A spot next to sunken lantern i (from sunken_lanterns(): LANTERNS)."""
    x, y = LANTERNS[i]
    return x + dx, y + dy


# ---------- helpers for the set pieces ----------

def built_local(build, x, y, z, yaw):
    """Run build() with the prop at the origin facing +y (local u = x, v = y, z up from the silt),
    then turn everything it made by yaw and move it to (x, y, z). Returns its parts."""
    before = len(PARTS)
    build()
    parts = PARTS[before:]
    for p in parts:
        cmds.rotate(0, -yaw, 0, p, pivot=(0, 0, 0), relative=True)
        cmds.move(x, z, y, p, relative=True)
    return parts


def disc(cx, cy, cz, rx, ry, h, mat, yaw=0.0, sides=20):
    """A flat round or oval plate lying down (rx across, ry along), h thick, centred on cx, cy, cz."""
    c = cmds.polyCylinder(r=1, h=h, sx=sides, sy=1, sz=1, ch=False)[0]
    cmds.scale(rx, 1, ry, c)
    cmds.makeIdentity(c, apply=True, s=True)
    return _place(c, cx, cy, cz, mat, yaw=yaw)


def strip(p0, p1, w, h, mat):
    """A flat band (a strap, a hand of a watch) from p0 to p1, w wide, h thick, lying flat."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 0.01
    yaw = math.degrees(math.atan2(dy, dx)) - 90.0
    return rbevel((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, w, L, h, mat,
                  r=min(0.3, h / 3.0), yaw=yaw, tilt_y=-math.degrees(math.atan2(p1[2] - p0[2], L)))


def flatten(obj, k, about_z):
    """Squash a part to k of its height round world height about_z (an empty sleeve lying flat)."""
    cmds.makeIdentity(obj, apply=True, t=True, r=True, s=True)      # so the squash is straight down, not along the part
    bb = cmds.exactWorldBoundingBox(obj)
    cmds.scale(1, k, 1, obj, pivot=((bb[0] + bb[3]) / 2, about_z, (bb[2] + bb[5]) / 2), relative=True)
    return obj


def cloth(x, y, yaw, v0, v1, nu, nv, span, lift, mat, thick=1.0):
    """A piece of fabric lying on the silt. Local rows v0..v1 (cm along the piece), each row from
    span(v) = (u_left, u_right); every point sits at the silt + lift(u, v). Turned by yaw round x, y."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    m = cmds.polyPlane(w=1, h=1, sx=nu, sy=nv, ch=False)[0]
    pts = []
    for px, _, pz in _verts(m):
        v = v0 + (pz + 0.5) * (v1 - v0)
        lo, hi = span(v)
        u = lo + (px + 0.5) * (hi - lo)
        wx, wy = x + u * c - v * s, y + u * s + v * c
        pts.append((wx, bed_z(wx, wy) + lift(u, v), wy))
    _set_verts(m, pts)
    cmds.polyExtrudeFacet(m + ".f[*]", keepFacesTogether=True, localTranslateZ=thick, ch=False)
    cmds.polySoftEdge(m, angle=70, ch=False)
    return keep(m, mat)


# ---------- set pieces ----------

def handbag(x, y, yaw):
    """Eileen's shoulder bag lying on its back in the silt, flap up and the clasp undone: a stiff
    leather body with side seams, a rounded flap, a brass turn-lock, D-rings, the strap lying in a
    loop and torn through. Her reading glasses have slid out beside it, the green key tag sticks
    out from under the flap."""
    z = bed_z(x, y)
    W, H, D = 30.0, 22.0, 10.0          # width, height (lying along v), depth (up)

    def build():
        zc = D / 2 - 2.5                                                                # sunk 2.5 cm
        rbevel(0, 0, zc, W, H, D, "bag_leather_mat", r=2.0, seg=3)                       # body
        for u in (-W / 2 - 0.05, W / 2 + 0.05):                                           # side seams (gussets)
            tube((u, -H / 2 + 2, zc + 0.5), (u, H / 2 - 2, zc + 0.5), 0.35, "bag_strap_mat", sides=5)
        top = zc + D / 2
        rbevel(0, 2.5, top + 0.45, W - 0.4, 15, 0.9, "bag_leather_mat", r=0.3)          # the flap, lifted a little
        disc(0, -5.0, top + 0.42, W / 2 - 0.2, 5.5, 0.84, "bag_leather_mat", sides=24)   # its rounded edge
        rbevel(0, -8.6, top + 1.0, 4.2, 2.6, 0.4, "brass_dull_mat", r=0.15)              # turn-lock plate
        disc(0, -8.6, top + 1.45, 0.9, 0.9, 0.6, "brass_dull_mat", sides=10)              # its knob
        rbevel(0, -11.2, zc + 2.0, 4.6, 0.5, 2.4, "brass_dull_mat", r=0.15)              # the catch on the front
        for u in (-W / 2 - 0.6, W / 2 + 0.6):                                             # D-rings
            ring(u, H / 2 - 3, top - 1.0, 1.4, 0.3, "brass_dull_mat", axis="x", sides=10)
        # the strap: 2.5 cm flat leather from one D-ring out in a loose loop; torn at the far end
        pts = [(-W / 2 - 1, H / 2 - 3, top - 2), (-W / 2 - 9, H / 2 + 4, 0.4), (-W / 2 - 16, H / 2 + 22, 0.3),
               (-4, H / 2 + 34, 0.3), (14, H / 2 + 28, 0.3), (W / 2 + 8, H / 2 + 12, 0.3)]
        for a, b in zip(pts, pts[1:]):
            strip(a, b, 2.5, 0.45, "bag_strap_mat")
        e = pts[-1]
        for k in (-0.7, 0.0, 0.8):                                                        # frayed, torn end
            tube((e[0], e[1], 0.3), (e[0] + 3.5 + k, e[1] - 2.2 + k * 1.5, 0.15), 0.22, "bag_strap_mat", sides=4)
        strip((W / 2 + 1, H / 2 - 3, top - 2), (W / 2 + 5, H / 2 + 3, 0.4), 2.5, 0.45, "bag_strap_mat")  # stub on the other ring
        # her reading glasses, slid out past the bag's top edge, folded
        gx, gy = 9.0, H / 2 + 9
        for sgn in (-1, 1):
            ring(gx + sgn * 3.0, gy, 0.6, 2.3, 0.22, "glasses_frame_mat", sides=14)         # rims
            disc(gx + sgn * 3.0, gy, 0.6, 2.15, 2.15, 0.14, "seeglass_jar_mat", sides=14)  # lenses
            tube((gx + sgn * 5.3, gy, 0.6), (gx + sgn * 4.6, gy - 9.5, 0.5), 0.18, "glasses_frame_mat", sides=4)  # folded arms
        tube((gx - 0.8, gy, 1.0), (gx + 0.8, gy, 1.0), 0.2, "glasses_frame_mat", sides=4)                        # bridge
        # the motel key on its green diamond tag, half out from under the flap
        rbevel(-8, H / 2 + 2.5, top - 2.2, 4.2, 4.2, 0.35, "key_tag_mat", r=0.12, yaw=45)
        ring(-8, H / 2 + 5.4, top - 2.2, 0.8, 0.15, "brass_dull_mat", sides=8)
        rbevel(-8, H / 2 + 8.0, top - 2.3, 0.9, 3.6, 0.25, "brass_dull_mat", r=0.08)    # key blade
        disc(-8, H / 2 + 6.4, top - 2.3, 1.3, 1.1, 0.25, "brass_dull_mat", sides=10)     # key bow
    built_local(build, x, y, z, yaw)
    return z


def research_case(x, y, yaw):
    """The 1974 researchers' aluminium field case, open: thin walls with a rolled rim, rusted corner
    caps, two latches and a handle on the front, foam with instrument cut-outs inside; its lid hinged
    up and back (egg-crate foam in the lid). Beside it a collapsed survey tripod and sample jars."""
    z = bed_z(x, y) - 2.0
    L, Wd, Hh, t = 52.0, 36.0, 17.0, 1.0

    def build():
        rbevel(0, 0, 0.6, L, Wd, 1.2, "case_alu_mat", r=0.4)                                         # bottom
        for sgn in (-1, 1):
            rbevel(sgn * (L / 2 - t / 2), 0, Hh / 2, t, Wd, Hh, "case_alu_mat", r=0.3)              # ends
            rbevel(0, sgn * (Wd / 2 - t / 2), Hh / 2, L - 2 * t, t, Hh, "case_alu_mat", r=0.3)      # front, back
            rbevel(sgn * (L / 2 - 0.3), 0, Hh - 0.7, 1.6, Wd + 0.6, 1.4, "case_rim_mat", r=0.4)    # rolled rim
            rbevel(0, sgn * (Wd / 2 - 0.3), Hh - 0.7, L - 1.0, 1.6, 1.4, "case_rim_mat", r=0.4)
        for u in (-1, 1):
            for v in (-1, 1):
                for h in (1.8, Hh - 1.8):
                    rbevel(u * (L / 2 - 0.6), v * (Wd / 2 - 0.6), h, 3.6, 3.6, 3.4, "case_rust_mat", r=0.8)   # corner caps
        rbevel(0, 0, Hh - 3.5, L - 2 * t - 0.2, Wd - 2 * t - 0.2, 4.0, "case_foam_mat", r=0.3)       # foam block
        for (u, v, a, b) in ((-12, 4, 16, 7), (10, -6, 20, 5), (14, 8, 6, 6)):                       # cut-outs
            rbevel(u, v, Hh - 1.48, a, b, 0.06, "case_slot_mat", r=0.02)
        for u in (-14, 14):                                                                         # latches
            rbevel(u, Wd / 2 + 0.5, Hh - 3.0, 4.5, 1.0, 5.0, "case_rust_mat", r=0.3)
        for u in (-8, 8):
            rbevel(u, Wd / 2 + 0.6, 10.0, 2.2, 1.2, 3.0, "case_rust_mat", r=0.3)                     # handle mounts
        tube((-8, Wd / 2 + 2.6, 9.0), (8, Wd / 2 + 2.6, 9.0), 1.0, "case_rust_mat", sides=8)        # handle
        # the lid, built closed on top, then swung up and back 110 degrees on its hinge
        before = len(PARTS)
        lt = 5.0
        rbevel(0, 0, Hh + lt - 0.6, L, Wd, 1.2, "case_alu_mat", r=0.4)
        for sgn in (-1, 1):
            rbevel(sgn * (L / 2 - t / 2), 0, Hh + lt / 2, t, Wd, lt, "case_alu_mat", r=0.3)
            rbevel(0, sgn * (Wd / 2 - t / 2), Hh + lt / 2, L - 2 * t, t, lt, "case_alu_mat", r=0.3)
        rbevel(0, 0, Hh + lt - 1.9, L - 2.2, Wd - 2.2, 1.4, "case_foam_mat", r=0.3)                  # egg-crate foam
        for i in range(7):
            for j in range(5):
                sphere(-19.5 + i * 6.5, -12 + j * 6, Hh + lt - 2.6, 2.4, "case_foam_mat", sides=6, scale=(1, 1, 0.45))
        for u in (-14, 14):
            rbevel(u, Wd / 2 + 0.5, Hh + 1.6, 4.0, 1.0, 2.4, "case_rust_mat", r=0.3)                  # latch keepers
        for p in PARTS[before:]:
            cmds.rotate(-110, 0, 0, p, pivot=(0, Hh, -Wd / 2), relative=True)
        tube((-L / 2 + 3, -Wd / 2 - 0.4, Hh), (L / 2 - 3, -Wd / 2 - 0.4, Hh), 0.6, "case_rim_mat", sides=8)   # hinge
        # a survey tripod, legs folded together, fallen beside it (wooden legs, metal feet)
        hx, hy = 70.0, 6.0
        tube((hx, hy, 6.0), (hx + 4, hy, 6.0), 6.0, "case_rust_mat", sides=12)                      # head plate
        for dy, dz in ((-2.2, 2.6), (2.2, 2.6), (0, 5.8)):
            a = (hx + 4, hy + dy, dz)
            m = (hx + 104, hy + dy * 2.5, max(1.6, dz - 0.8))
            e = (hx + 150, hy + dy * 3.2, 1.1)
            tube(a, m, 1.6, "tripod_wood_mat", sides=8)
            tube(m, e, 1.05, "case_rust_mat", sides=8)
            tube(e, (e[0] + 4, e[1], 0.8), 0.5, "case_rust_mat", sides=6)                          # spike foot
        # sample jars: two upright, one on its side; each with a lid and a paper label
        for (u, v, lying) in ((-45, 20, False), (-53, 7, False), (-42, -16, True)):
            if lying:
                tube((u - 6, v, 4.0), (u + 6, v, 4.0), 4.0, "seeglass_jar_mat", sides=12)
                tube((u + 6, v, 4.0), (u + 8, v, 4.0), 3.4, "case_rust_mat", sides=12)
                tube((u - 3, v, 4.0), (u + 3, v, 4.0), 4.06, "jar_label_mat", sides=12)
            else:
                frustum(u, v, 0, 13, 4, 4, "seeglass_jar_mat", sides=12)
                frustum(u, v, 13, 15.5, 3.4, 3.4, "case_rust_mat", sides=12)
                frustum(u, v, 4, 10, 4.06, 4.06, "jar_label_mat", sides=12, open_ends=True)
    built_local(build, x, y, z, yaw)
    return z + Hh - 1.4                                                                   # the log lies on the foam


def flat_rock(cx, cy, cz, sx, sy, sz, mat, seed, yaw=0.0):
    """A flat slab of broken stone: chipped like angular(), its top split off flat (somewhere to set
    a watch). Returns the height of its top."""
    r = random.Random(seed)
    m = cmds.polySphere(r=1, sx=12, sy=8, ch=False)[0]
    pts = []
    for x_, y_, z_ in _verts(m):
        k = 1.0 + r.uniform(-0.1, 0.1)
        pts.append([x_ * k, y_ * k, z_ * k])
    for _ in range(7):
        a, b = r.uniform(0, 6.283), r.uniform(-0.3, 0.5)
        n = (math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b))
        d = r.uniform(0.7, 0.9)
        for q in pts:
            t_ = q[0] * n[0] + q[1] * n[1] + q[2] * n[2]
            if t_ > d:
                for i in range(3):
                    q[i] -= (t_ - d) * n[i]
    for q in pts:
        q[1] = max(min(q[1], 0.45), -0.5)                 # split flat on top, flat underneath
    _set_verts(m, [tuple(q) for q in pts])
    cmds.scale(sx / 2.0, sz / 2.0, sy / 2.0, m)
    cmds.rotate(0, yaw, 0, m)
    cmds.move(cx, cz, cy, m)
    cmds.makeIdentity(m, apply=True, t=True, r=True, s=True)
    cmds.polySoftEdge(m, angle=35, ch=False)
    keep(m, mat)
    return cz + 0.45 * sz / 2.0


def watch(x, y):
    """Freedman's watch on a flat broken rock: a steel case with a bezel, crown and lugs, a cream face
    with hour marks and the hands stopped at ten past eleven, a domed crystal, the leather strap
    rotted through (one half short and broken, the other with its buckle)."""
    z = bed_z(x, y)
    top = flat_rock(x, y, z + 4, 46, 34, 20, "rock_mat", seed=77, yaw=15)

    def build():
        frustum(0, 0, 0, 0.9, 2.0, 1.9, "watch_steel_mat", sides=20)                          # case
        ring(0, 0, 0.95, 1.85, 0.2, "watch_steel_mat", sides=20)                              # bezel
        disc(0, 0, 0.92, 1.68, 1.68, 0.06, "watch_face_mat", sides=20)                        # face
        for k in range(12):                                                                    # hour marks
            a = math.radians(90 - k * 30)
            rbevel(math.cos(a) * 1.4, math.sin(a) * 1.4, 0.97, 0.12, 0.35 if k % 3 else 0.5, 0.03,
                   "watch_hand_mat", r=0.01, yaw=math.degrees(a) - 90)
        for ang, L in ((90 - (11 + 10 / 60.0) * 30, 0.95), (90 - 10 * 6, 1.4)):               # hands at 11:10
            a = math.radians(ang)
            strip((0, 0, 1.0), (math.cos(a) * L, math.sin(a) * L, 1.0), 0.14, 0.03, "watch_hand_mat")
        sphere(0, 0, 0.95, 1.7, "watch_glass_mat", sides=16, scale=(1, 1, 0.12))              # crystal
        tube((2.0, 0, 0.5), (2.6, 0, 0.5), 0.3, "watch_steel_mat", sides=8)                   # crown
        for sgn in (-1, 1):
            for su in (-1, 1):
                rbevel(su * 0.8, sgn * 2.3, 0.45, 0.5, 1.2, 0.6, "watch_steel_mat", r=0.1)  # lugs
        strip((0, 2.6, 0.3), (0.3, 7.5, 0.2), 1.8, 0.35, "watch_strap_mat")                 # strap, buckle side
        strip((0.3, 7.5, 0.2), (0.5, 10.5, 0.2), 1.8, 0.35, "watch_strap_mat")
        ring(0.5, 10.0, 0.45, 1.0, 0.13, "watch_steel_mat", axis="y", sides=10)             # buckle
        strip((0, -2.6, 0.3), (-0.4, -5.2, 0.2), 1.8, 0.35, "watch_strap_mat")              # short half, rotted
        for k in (-0.5, 0.4):
            tube((-0.4 + k, -5.2, 0.2), (-0.6 + k * 1.6, -6.4, 0.18), 0.15, "watch_strap_mat", sides=4)
    built_local(build, x, y, top, 25)
    return top + 1.0


def coat(x, y, yaw):
    """Her long wool coat lying face up and open on the basin floor, as if someone had lain in it:
    the back (dark lining up), two fronts with the lining showing between them, lapels, a collar,
    sleeves flung out flat, horn buttons, pocket flaps.
    (x, y) is the middle of the coat."""
    Lc = 116.0
    half = lambda v: 30.0 - 7.0 * (v + Lc / 2) / Lc                    # hem wider than the shoulders
    gap = lambda v: 2.5 + 14.4 * max(0.0, 0.5 - v / Lc) ** 1.3        # open more toward the hem

    def F(u, v):                                                       # drape: long folds down the coat
        return 1.3 * max(0.0, math.sin(u * 0.27 + 0.8 * math.sin(v * 0.045))) ** 2 + 0.35 * math.sin(v * 0.11 + u * 0.06)

    def lifted(base):
        def f(u, v):
            e = 1.0 - min(1.0, abs(u) / (half(v) + 1.0)) ** 5             # edges settle into the silt
            return base + (F(u, v) + 0.4) * e + 0.05 * (1 - e)
        return f
    v0, v1 = -Lc / 2, Lc / 2
    cloth(x, y, yaw, v0, v1 + 3, 16, 30, lambda v: (-half(v), half(v)), lifted(0.3), "coat_lining_mat", thick=0.9)       # back (lining up)
    cloth(x, y, yaw, v0, v1, 9, 30, lambda v: (-half(v) - 0.4, -gap(v)), lifted(1.35), "coat_wool_mat", thick=1.1)        # left front
    cloth(x, y, yaw, v0, v1, 9, 30, lambda v: (gap(v), half(v) + 0.4), lifted(1.35), "coat_wool_mat", thick=1.1)          # right front
    lap = lambda v: 11.0 * max(0.0, (v - 14.0) / (v1 - 14.0)) ** 0.8
    cloth(x, y, yaw, 14.0, v1 - 2, 4, 12, lambda v: (-gap(v) - lap(v) - 0.01, -gap(v)), lifted(2.6), "coat_wool_mat", thick=0.8)  # lapels
    cloth(x, y, yaw, 14.0, v1 - 2, 4, 12, lambda v: (gap(v), gap(v) + lap(v) + 0.01), lifted(2.6), "coat_wool_mat", thick=0.8)
    cloth(x, y, yaw, v1 - 3, v1 + 9, 10, 3, lambda v: (-15.0, 15.0), lambda u, v: 3.6 + 0.5 * math.cos(u * 0.2),
          "coat_wool_mat", thick=1.2)                                                                                       # collar
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    at = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
    for sgn, elbow, cuff in ((-1, (-50, 30), (-60, -6)), (1, (52, 46), (80, 56))):        # sleeves: one down, one flung out
        sh = at(sgn * (half(v1 - 10) - 2), v1 - 10)
        el, cu = at(*elbow), at(*cuff)
        R = 7.0
        pa = (sh[0], sh[1], bed_z(*sh) + 3.0)
        pb = (el[0], el[1], bed_z(*el) + 2.6)
        pc = (cu[0], cu[1], bed_z(*cu) + 2.4)
        for p, q, r_ in ((pa, pb, R), (pb, pc, R * 0.88)):
            flatten(tube(p, q, r_, "coat_wool_mat", sides=12), 0.42, (p[2] + q[2]) / 2)
        flatten(sphere(pb[0], pb[1], pb[2], R * 0.95, "coat_wool_mat", sides=10), 0.42, pb[2])            # the bend
        d = [pc[i] - pb[i] for i in range(3)]
        n = math.sqrt(sum(k * k for k in d))
        cf = tuple(pc[i] - d[i] / n * 7 for i in range(3))
        flatten(tube(cf, pc, R * 0.92, "coat_wool_mat", sides=12), 0.45, pc[2])                            # turned cuff
        flatten(tube(pc, tuple(pc[i] + d[i] / n * 0.5 for i in range(3)), R * 0.6, "coat_lining_mat", sides=12), 0.4, pc[2])
    top = lambda u, v: bed_z(*at(u, v)) + lifted(1.35)(u, v) + 1.1
    for v in (-22.0, -4.0, 14.0):                                                             # horn buttons
        u = gap(v) + 4.5
        bx, by = at(u, v)
        frustum(bx, by, top(u, v), top(u, v) + 0.7, 1.6, 1.4, "coat_button_mat", sides=12)
        hu = -gap(v) - 4.5
        hx, hy = at(hu, v)                                                                    # their buttonholes
        rbevel(hx, hy, top(hu, v) + 0.04, 2.6, 0.5, 0.1, "coat_lining_mat", r=0.03, yaw=yaw)
    for sgn in (-1, 1):                                                                       # pocket flaps
        u, v = sgn * 17.0, -30.0
        px, py = at(u, v)
        rbevel(px, py, top(u, v) + 0.35, 16, 6, 0.7, "coat_wool_mat", r=0.25, yaw=yaw)
    return bed_z(x, y) + 6.0


SET_CLEAR = []      # (x, y, radius): the story set pieces; sunken trees and the scatter keep away


def clear_spot(x, y, need):
    """Nudge a set piece's spot until no sunken tree (TREE_SEGS) or rubble rock (RUBBLE) is within need cm;
    the scatter then keeps off it too (SET_CLEAR)."""
    def worst(px, py):
        d = 1e9
        for (ax, ay, bx, by, r_) in TREE_SEGS:
            vx, vy = bx - ax, by - ay
            t_ = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy or 1)))
            d = min(d, math.hypot(px - ax - vx * t_, py - ay - vy * t_) - r_)
        for (rx, ry, sz) in RUBBLE:
            d = min(d, math.hypot(px - rx, py - ry) - sz * 0.75)
        return d
    best = (x, y)
    for k in range(60):
        a, rr = k * 2.4, 25.0 * k ** 0.8
        px, py = x + math.cos(a) * rr, y + math.sin(a) * rr
        if worst(px, py) > need and abs(px - path_x(py)) < half_width(py) * 0.7:
            best = (px, py)
            break
    SET_CLEAR.append((best[0], best[1], need))
    return best


def story_set():
    """Build the clue set pieces (kept clear of the sunken trees) and note where each clue's page/object goes."""
    bx, by = clear_spot(*_lantern_side(1, -120, 70), 110)
    CLUE_SPOTS["bag"] = (bx, by, handbag(bx, by, 30) + 20, 30)
    cx_, cy_ = clear_spot(*_lantern_side(3, -160, 40), 170)
    CLUE_SPOTS["log_1974"] = (cx_, cy_, research_case(cx_, cy_, 160), 160)      # front toward you as you come down the gully
    wx, wy = clear_spot(*_lantern_side(6, 140, 30), 90)
    CLUE_SPOTS["watch"] = (wx, wy, watch(wx, wy), 0)
    ky = 16300
    kx, ky = clear_spot(path_x(ky), ky, 140)
    CLUE_SPOTS["last_page"] = (kx, ky, coat(kx, ky, 10), 10)


# ---------- the figure (a prop) ----------

def figure_parts():
    """Eileen's silhouette (STORY.md): shoulder-length 90s hair, long wool coat with the collar up,
    a handbag strap over one shoulder. ~168 cm, feet at the origin, facing -y (toward you)."""
    lathe(0, 0, [(10, 16), (40, 21), (80, 20), (110, 17), (130, 16), (138, 13)], "figure_mat", sides=14)   # coat to the knees, shoulders
    for sgn in (-1, 1):
        tube((sgn * 7, 0, 0), (sgn * 7, 0, 14), 4.2, "figure_mat", sides=6)          # legs below the coat
        tube((sgn * 17, 0, 134), (sgn * 21, -3, 86), 5.0, "figure_mat", sides=6)     # arms hanging
    frustum(0, 0, 135, 146, 9, 6, "figure_mat", sides=10)                             # collar up
    sphere(0, 0, 156, 10.5, "figure_mat", sides=10, scale=(0.9, 1.0, 1.15))           # head
    rsoft(0, 2, 150, 24, 20, 26, "figure_mat", jitter=1.5, smooth=1, seed=7)           # shoulder-length hair
    tube((-14, -2, 136), (12, -9, 100), 1.0, "figure_mat", sides=4)                   # handbag strap across


# ---------- the hunter (a prop) ----------

def fin(outline, thick, mat="hunter_skin_mat"):
    """A thin fin standing upright in the hunter's own plane (x along the body, z up): outline = (x, z) points."""
    f = cmds.polyCreateFacet(p=[(x, z, 0.0) for x, z in outline], ch=False)[0]
    cmds.polyTriangulate(f, ch=False)
    cmds.polyExtrudeFacet(f + ".f[*]", keepFacesTogether=True, localTranslateZ=thick, ch=False)
    cmds.move(0, 0, -thick / 2.0, f, relative=True)
    cmds.makeIdentity(f, apply=True, t=True)
    return keep(f, mat)


def loft(x0, x1, rows, sides, section, mat, seed=0, belly=None):
    """One smooth closed mesh along the hunter's length (x0 -> x1, Unreal x; y across, z up).
    section(t, a) -> (y, z) for t 0..1 along it and a = the angle round it (0 = top). A little
    random unevenness so it is not machine-perfect. belly(t, a) -> True: that face gets
    hunter_belly_mat (the paler underside)."""
    r = random.Random(seed)
    c = cmds.polyCylinder(r=1, h=1, sx=sides, sy=rows, sz=0, ch=False)[0]
    wob = [1.0 + r.uniform(-0.035, 0.035) for _ in range(rows + 1)]
    pts = []
    for vx, vy, vz in _verts(c):
        t = vy + 0.5
        k = math.hypot(vx, vz)
        a = math.atan2(vx, vz)
        y, z = section(t, a)
        w = wob[min(rows, int(round(t * rows)))]
        pts.append((x0 + (x1 - x0) * t, z * k * w, y * k * w))
    _set_verts(c, pts)
    cmds.polySoftEdge(c, angle=80, ch=False)
    keep(c, mat)
    if belly:
        faces = []
        for f in range(cmds.polyEvaluate(c, face=True)):
            vs = [int(v) for v in cmds.polyInfo(f"{c}.f[{f}]", faceToVertex=True)[0].split()[2:]]
            p = [pts[v] for v in vs]
            cx = sum(q[0] for q in p) / len(p)
            cy = sum(q[1] for q in p) / len(p)
            cz = sum(q[2] for q in p) / len(p)
            if belly((cx - x0) / (x1 - x0), math.atan2(cz, cy)):
                faces.append(f"{c}.f[{f}]")
        if faces:
            cmds.sets(faces, edit=True, forceElement="hunter_belly_matSG")
    return c


def hunter_parts():
    """The red-lure hunter, built like a real deep-sea predator (a dragonfish / anglerfish made
    eel-long, ~4.6 m): one smooth body, flattened side to side, thickest behind the head and
    tapering to a thin tail with ribbon fins above and below; a heavy skull with milky dead eyes in
    sockets and gill slits behind; the lower jaw hanging open on its hinge, both jaws lined with
    glassy fangs of different lengths (the longest at the front); a dark throat; small side fins;
    two rows of faint red light-dots along the belly; and growing from the top of the skull a thin
    whip of a stalk arching forward over the mouth to the glowing red lure, trailing threads.
    Nose toward +x, as before (snout ~x 215, lure ~x 262)."""
    SNOUT, GILL, TAIL = 215.0, 105.0, -450.0

    def body(t, a):                     # gill to tail tip: half-height rz, half-width ry (taller than wide)
        rz = 30.0 * (1 - t) ** 0.55 * (0.92 + 0.08 * math.cos(t * 9)) + 2.0
        ry = rz * (0.72 - 0.25 * t)
        z = 3.0 * math.sin(t * 5.0)                                     # a slight sag in the spine
        return ry * math.sin(a), z + rz * math.cos(a)
    loft(GILL + 25, TAIL, 40, 18, body, "hunter_skin_mat", seed=31,
         belly=lambda t, a: abs(a) > 2.0 and t < 0.93)

    def skull_r(x):
        u = (SNOUT - x) / (SNOUT - GILL + 10)
        return 4 + 26 * min(1.0, u / 0.75) ** 0.7

    def skull(t, a):                    # snout to past the gill: round on top, flat underneath (the roof of the mouth)
        x = SNOUT + (GILL - 10 - SNOUT) * t
        rz = skull_r(x)
        y, z = rz * 0.95 * math.sin(a), rz * math.cos(a)
        if z < 0:
            z *= 0.18
        return y, z + 4.0 * t
    loft(SNOUT, GILL - 10, 16, 18, skull, "hunter_skin_mat", seed=32)
    def throat(t, a):                   # the dark inside of the mouth: tapers with the skull, stays inside it
        x = SNOUT - 12 + (GILL - (SNOUT - 12)) * t
        rz = skull_r(x)
        return rz * 0.95 * 0.7 * math.sin(a), -1.0 + rz * 0.22 * math.cos(a)
    loft(SNOUT - 12, GILL, 10, 12, throat, "hunter_mouth_mat", seed=35)

    r = random.Random(33)
    for side in (-1, 1):                # upper fangs along the jaw edge, hanging; longest at the front
        for k in range(11):
            x = SNOUT - 8 - k * 8.5
            ry = skull_r(x) * 0.95 * 0.86
            L = (16 if k < 2 else 9 if k < 5 else 5) * r.uniform(0.75, 1.15)
            frustum(x, side * ry, -L - 1, -1, 0.15, 1.1 + L * 0.04, "hunter_teeth_mat", sides=5)

    # the lower jaw: built shut under the skull, then dropped open 30 degrees on its hinge
    before = len(PARTS)

    def jaw_r(x):
        u = (SNOUT - 4 - x) / (SNOUT - GILL - 19)
        return 3 + 15 * min(1.0, u / 0.8) ** 0.8, (4 + 24 * min(1.0, u / 0.8) ** 0.7) * 0.9

    def jaw(t, a):
        x = SNOUT - 4 + (GILL + 15 - (SNOUT - 4)) * t
        rz, ry = jaw_r(x)
        y, z = ry * math.sin(a), rz * math.cos(a)
        if z > 0:
            z *= 0.15                                                   # its flat top: the floor of the mouth
        return y, z - 2.5
    loft(SNOUT - 4, GILL + 15, 14, 16, jaw, "hunter_skin_mat", seed=34, belly=lambda t, a: abs(a) > 2.2)
    for side in (-1, 1):
        for k in range(10):
            x = SNOUT - 12 - k * 8.5
            ry = jaw_r(x)[1] * 0.8
            L = (13 if k < 2 else 7 if k < 5 else 4) * r.uniform(0.75, 1.15)
            frustum(x, side * ry, -2, L - 2, 1.0 + L * 0.04, 0.15, "hunter_teeth_mat", sides=5)
    for p in PARTS[before:]:
        cmds.rotate(0, 0, -30, p, pivot=(GILL + 18, -3, 0), relative=True)

    for side in (-1, 1):                # milky dead eyes sunk in sockets, gill slits, side fins
        sphere(182, side * 19.5, 12, 6.0, "hunter_skin_mat", sides=10, scale=(1.2, 0.6, 1.0))
        sphere(183, side * 21.5, 12.5, 4.4, "hunter_eye_mat", sides=12)
        for k in range(4):
            rbevel(GILL + 8 - k * 7, side * 22.5, 4, 2.2, 1.2, 30 - k * 3, "hunter_mouth_mat", r=0.5,
                   yaw=side * 8, tilt_x=-10)
        f = fin([(0, 0), (-10, 14), (-34, 20), (-40, 6), (-30, -2)], 0.8, "hunter_fin_mat")
        cmds.rotate(side * 75, 0, 0, f, pivot=(0, 0, 0), relative=True)
        cmds.move(GILL - 12, -12, side * 19, f, relative=True)
    for side in (-1, 1):                # two rows of faint red light-dots along the belly
        for k in range(16):
            t = 0.03 + k * 0.045
            x = GILL + 25 + (TAIL - GILL - 25) * t
            rz = 30.0 * (1 - t) ** 0.55 + 2.0
            ry = rz * (0.72 - 0.25 * t)
            sphere(x, side * ry * 0.62, 3.0 * math.sin(t * 5.0) - rz * 0.78, 1.1, "hunter_photo_mat", sides=6)
    # ribbon fins above and below the back half, and the tail fin
    fin([(60, 24), (20, 36), (-60, 44), (-160, 40), (-250, 28), (-320, 16), (-440, 6), (-440, 2), (-320, 8), (-250, 18),
         (-160, 26), (-60, 28), (20, 24)], 1.0, "hunter_fin_mat")
    fin([(-80, -18), (-160, -30), (-250, -24), (-330, -14), (-440, -5), (-440, -1), (-330, -8), (-250, -14), (-160, -18), (-80, -12)],
        0.9, "hunter_fin_mat")
    fin([(-400, 0), (-430, 18), (-470, 30), (-490, 10), (-490, -10), (-470, -26), (-430, -15)], 1.2, "hunter_fin_mat")
    # the lure: a thin whip from the top of the skull, arching forward over the mouth
    pts = [(165, 0, 26), (175, 0, 60), (195, 0, 90), (222, 0, 104), (248, 0, 100), (260, 0, 92)]
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        tube(a, b, 2.4 - k * 0.3, "hunter_skin_mat", sides=8)
        if k < len(pts) - 2:
            sphere(b[0], b[1], b[2], 2.4 - (k + 1) * 0.3, "hunter_skin_mat", sides=8)
    sphere(262, 0, 84, 21, "hunter_lure_mat", sides=14, scale=(1.0, 1.0, 1.15))                     # the glowing bulb
    for dy, L in ((-6, 30), (2, 42), (7, 26)):                                                      # threads trailing under it
        tube((262 + dy * 0.5, dy, 64), (262 + dy, dy * 1.6, 64 - L), 0.45, "hunter_skin_mat", sides=4)


# ---------- the breather (a prop) ----------

def breather_parts():
    """The thing in the lake, asleep: a vast back (~28 x 17 m, 7 m high) rising out of the silt, armoured
    in overlapping plates like a woodlouse, a ridge of spines down the middle, ribs arching down its
    sides into the silt, gill slits along its flank, and its head buried at the +x end with a tall stalk
    ending in a red bulb: the light the lanterns copy."""
    rsoft(0, 0, 40, 2900, 1500, 900, "breather_skin_mat", jitter=40, smooth=2, seed=9, div=(6, 3, 4))   # the body under the plates
    n = 13
    for i in range(n):
        t = i / (n - 1.0)                                    # tail (-x) to head (+x)
        x = -1300 + t * 2450
        prof = math.sin(math.pi * (0.08 + 0.84 * t)) ** 0.6
        h, w = 160 + 560 * prof, 700 + 1000 * prof
        zc = h * 0.42
        rsoft(x, 0, zc, 300, w, h, "breather_plate_mat", jitter=14, smooth=2, seed=20 + i, tilt_x=9)        # a plate, overlapping the next
        rsoft(x + 120, 0, zc + h * 0.47, 70, w * 0.82, 26, "breather_rib_mat", jitter=6, smooth=1, seed=40 + i, tilt_x=9)   # its rear lip
        top = zc + h / 2
        frustum(x + 30, 0, top - 40, top + 60 + 90 * prof, 30 + 10 * prof, 3, "breather_rib_mat", sides=6)  # spine
        for sgn in (-1, 1):                                  # a rib arching down each side
            a = (x, sgn * w * 0.28, top - 25)
            b = (x + 25, sgn * w * 0.47, zc - 10)
            c = (x + 45, sgn * w * 0.55, -90)
            tube(a, b, 22 + 16 * prof, "breather_rib_mat", sides=8)
            sphere(b[0], b[1], b[2], 22 + 16 * prof, "breather_rib_mat", sides=8)
            tube(b, c, 18 + 12 * prof, "breather_rib_mat", sides=8)
    rsoft(1330, 0, 120, 720, 1150, 520, "breather_skin_mat", jitter=30, smooth=2, seed=60, div=(4, 3, 4))   # the head, mostly buried
    for sgn in (-1, 1):
        rsoft(1450, sgn * 300, 340, 260, 180, 110, "breather_plate_mat", jitter=10, smooth=2, seed=61 + sgn)  # brow
        rbevel(1500, sgn * 300, 300, 120, 10, 8, "breather_gill_mat", r=2, yaw=sgn * 12)                 # an eye, shut
        for k in range(5):                                                                            # gill slits
            gx = 760 + k * 85
            rbevel(gx, sgn * 690, 240, 14, 30, 230, "breather_gill_mat", r=4, tilt_x=-12, yaw=sgn * 4)
    # the stalk: the bulb hangs ~8 m over the lakebed (the prop sits 3 m into the silt), low enough to
    # glow through the murk as you walk up (at 20 m the fog hid it: 2026-12-08)
    pts = [(1420, 0, 330), (1360, 130, 640), (1290, 110, 880), (1190, 60, 990)]
    for a, b in zip(pts, pts[1:]):
        tube(a, b, 34, "breather_skin_mat", sides=10)
        sphere(b[0], b[1], b[2], 34, "breather_skin_mat", sides=10)
    sphere(1180, 55, 1045, 70, "breather_lure_mat", sides=14)                                       # its red bulb (r190 looked way too big)
