"""Write Chapter 2's HUD logic (BP_Ch2HUD's Event Graph) as paste-able node text.

    python make_ch2_hud.py > hud_ch2.txt

It is Chapter 1's generator (RESEARCH_PROJECT_1/tools/make_interact_nodes.py, the whole interaction
system: E to read, the reading screen in the right hand, objective lines, the flashlight, the title
screen, the opening, pause, the ending) with Chapter 2's numbers and words swapped in:
  - the opening text from RESEARCH_PROJECT_2/clues.json, and the card after it = Eileen's MISSING
    poster (T_Ch2_Card, unreal/ch2_ui.py) instead of the postcard
  - the title camera pushes north up the lakebed from under the dock
  - the ending: "That's not her handwriting." -> "Eleven months later." -> the final shot (BP_FinalShot
    placed in the Lakebed showing the i miss you bug postcard) -> back to the main title (Chapter 1's)
  - the title menu offers "1  CHAPTER 1" instead of Chapter 1's "2  CHAPTER 2"
"""
import io
import json
import os
import sys
from contextlib import redirect_stdout

RP2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP1_TOOLS = os.path.join(os.path.dirname(RP2), "RESEARCH_PROJECT_1", "tools")
GEN = os.path.join(RP1_TOOLS, "make_interact_nodes.py")
TEXT = json.load(open(os.path.join(RP2, "clues.json"), encoding="utf-8"))["game_text"]
START = json.load(open(os.path.join(RP2, "export", "sets_lakebed.json")))["start"]

src = open(GEN, encoding="utf-8").read()
SWAPS = [
    ('os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "clues.json")', repr(os.path.join(RP2, "clues.json"))),
    ('"/Game/Horror/Interact/BP_HorrorHUD.BP_HorrorHUD:EventGraph"', '"/Game/Chapter2/Blueprints/BP_Ch2HUD.BP_Ch2HUD:EventGraph"'),
    ('POSTCARD_TEX = "/Game/Horror/UI/T_Paper_Postcard.T_Paper_Postcard"', 'POSTCARD_TEX = "/Game/Chapter2/UI/T_Ch2_Card.T_Ch2_Card"'),
    ('END_LINE = "this isn\'t Cas."', "END_LINE = " + repr(TEXT["ending_last_line"])),
    ('draw("One year later.",', "draw(" + repr(TEXT["ending_card"]) + ","),
    # one game (2026-12-14): Chapter 2's ending goes back to the main title (Chapter 1's), and its title menu has Chapter 1
    ('LEVEL_NAME = "Lakebed"', 'LEVEL_NAME = "MotelLake"'),
    ('CHAPTER_KEY, CHAPTER_ITEM, OTHER_LEVEL = "2", "C H A P T E R   2", "Lakebed"', 'CHAPTER_KEY, CHAPTER_ITEM, OTHER_LEVEL = "1", "C H A P T E R   1", "MotelLake"'),
    ("PUSH_FROM, PUSH_SPEED, PUSH_MAX = (1500.0, 14150.0, 260.0), 6.5, 800.0",
     "PUSH_FROM, PUSH_SPEED, PUSH_MAX = ({:.1f}, {:.1f}, {:.1f}), 5.0, 700.0".format(START[0], START[1] - 500, START[2] + 60)),
    # Chapter 2's opening is a paragraph longer than Chapter 1's: the poster card sat on top of its last line
    # ("So I'm going in."). Smaller and lower, under the text (2026-12-01).
    ("    CH = g.mul(H, 0.33)", "    CH = g.mul(H, 0.25)"),
    # underwater, the wind is the current moving past (tools/make_ch2_sounds.py)
    ('"/Game/Horror/Audio/S_wind_loop.S_wind_loop"', '"/Game/Chapter2/Audio/S_ch2_current_loop.S_ch2_current_loop"'),
    ('("B", "real", g.mul(H, 0.2475))])),\n        ("ScreenY", "float", g.mul(H, 0.6)), ("ScreenW", "float", g.mul(H, 0.495))',
     '("B", "real", g.mul(H, 0.1875))])),\n        ("ScreenY", "float", g.mul(H, 0.72)), ("ScreenW", "float", g.mul(H, 0.375))'),
]
for a, b in SWAPS:
    if a not in src:
        sys.exit("Chapter 1's generator changed, can't find: " + a)
    src = src.replace(a, b)

ns = {"__name__": "ch2_hud", "__file__": GEN}
exec(compile(src, GEN, "exec"), ns)

# ---- Chapter 2's own sounds (tools/make_ch2_sounds.py, unreal/place_sounds2.py) in place of Chapter 1's dry-land
# ones: the insects become Cas's breathing (with its bubbles), the walking music the score, wood/grass steps silt
CH2_SND = {"bugs_loop": "cas_breath_loop", "music_loop": "score_loop", "step_wood_3": "step_silt_1", "step_grass_3": "step_silt_2"}
_ch1_snd = ns["SND"]
ns["SND"] = lambda n: (f"/Game/Chapter2/Audio/S_ch2_{CH2_SND[n]}.S_ch2_{CH2_SND[n]}" if n in CH2_SND else _ch1_snd(n))
CH2 = lambda n: f"/Game/Chapter2/Audio/S_ch2_{n}.S_ch2_{n}"
ns["VOL"].update(bugs=0.55, music=0.5, step=0.7)

# ---- the hunter (Chapter 2), rigged (maya/rig_hunter.py, unreal/hunter_rig.py): its bones swim it, and every
# frame this moves the whole fish round its ring (ORBIT rad/s) and turns it the way it swims.
# REAL SIGHT: it sees you only with its lure light: you have to be in front of the lure (within SIGHT_CONE degrees
# of the way it faces), within SIGHT_DIST, and nothing in between (a line from the lure to you: a rock, a sunken
# tree or the bank hides you). Seen, Cas warns herself (at most every NOTICE_GAP s); held in its light for
# CATCH_AFTER seconds it has you: the growl, the picture warps, and you wake back at the checkpoint. Out of its
# light the count drains away again. Swim right into it (within BUMP_DIST of the lure) and it has you anyway.
SETS = json.load(open(os.path.join(RP2, "export", "sets_lakebed.json")))
HUNT_C = SETS["hunter"]
HUNTER_R, ORBIT = 600.0, 0.11                # make_lakebed HUNTER_R; the old material Orbit speed
LURE = (262.0, 84.0)                          # the lure bulb: this far ahead of the fish's pivot, this high
SIGHT_DIST, SIGHT_CONE = 1400.0, 38.0         # cm, degrees either side of its nose
CATCH_AFTER, BUMP_DIST = 1.4, 260.0
CHECKPOINT = SETS["checkpoint"]
CAUGHT_LINE = "It had me... Its light. I can't let that light find me."
NOTICE_GAP = 6.0
NOTICE_LINE = "Its light's on me. Get behind something. Now."
# ---- the red-lit figure (unreal/lure_figure.py): ONE figure that keeps going on ahead. Come within FIG_NEAR of it
# (it has already dissolved by then, M_Ch2_Figure) and it stands again at the next spot, turned toward you. The
# second spot is the middle of the hunter's ring: the lake's lure drawing you into the hunter's light.
FIG = SETS["figures"]
FIG_SPOTS = [FIG[0][:3], [HUNT_C[0], HUNT_C[1], HUNT_C[2] - 260.0], FIG[1][:3], FIG[2][:3], FIG[3][:3],
             [0.0, 0.0, -60000.0]]          # last: gone (far under the lakebed)
FIG_NEAR = 1000.0
FIG_CLASS = "/Game/Chapter2/Blueprints/BP_Ch2Figure.BP_Ch2Figure_C"
HUNTER_CLASS = "/Script/Engine.SkeletalMeshActor"


def hunter_logic(g):
    MATH, STATICS, ACTOR, HUD, SYS = ns["MATH"], ns["STATICS"], ns["ACTOR"], ns["HUD"], ns["SYS"]
    add = lambda x, y: g.pure(MATH, "Add_DoubleDouble", [("A", "real", x), ("B", "real", y)])
    sub = lambda x, y: g.pure(MATH, "Subtract_DoubleDouble", [("A", "real", x), ("B", "real", y)])
    vadd = lambda x, y: g.pure(MATH, "Add_VectorVector", [("A", "vector", x), ("B", "vector", y)], ty="vector")
    vsub = lambda x, y: g.pure(MATH, "Subtract_VectorVector", [("A", "vector", x), ("B", "vector", y)], ty="vector")
    vec = lambda x, y, z: g.pure(MATH, "MakeVector", [("X", "real", x), ("Y", "real", y), ("Z", "real", z)], ty="vector")
    AND = lambda x, y: g.pure(MATH, "BooleanAND", [("A", "bool", x), ("B", "bool", y)], ty="bool")
    OR = lambda x, y: g.pure(MATH, "BooleanOR", [("A", "bool", x), ("B", "bool", y)], ty="bool")
    less = lambda x, y: g.pure(MATH, "Less_DoubleDouble", [("A", "real", x), ("B", "real", y)], ty="bool")
    more = lambda x, y: g.pure(MATH, "Greater_DoubleDouble", [("A", "real", x), ("B", "real", y)], ty="bool")
    g.row(-12000, 9000)
    tick = g.event(ACTOR, "ReceiveTick", [("DeltaSeconds", "float")])
    dt = tick.o["DeltaSeconds"]
    t_hunt, t_fig = g.sequence(tick.then, 2)
    pawn = lambda: g.pure(HUD, "GetOwningPawn", ty="actor")
    ploc = lambda: g.pure(ACTOR, "K2_GetActorLocation", ty="vector", target=(pawn(), "actor"))
    playing = g.not_(OR(g.get("Title", "bool"), OR(g.get("Opening", "bool"), g.get("Ending", "bool"))))
    rested = more(g.now(), add(g.get("CatchT", "real"), 4.0))

    # move the hunter round its ring, nose along the way it swims (anticlockwise: heading = angle + 90 degrees)
    ang = g.mul(g.now(), ORBIT)
    c = g.pure(MATH, "Cos", [("A", "real", ang)])
    s_ = g.pure(MATH, "Sin", [("A", "real", ang)])
    body = vec(add(HUNT_C[0], g.mul(c, HUNTER_R)), add(HUNT_C[1], g.mul(s_, HUNTER_R)), HUNT_C[2])
    fwd = vec(g.mul(s_, -1.0), c, 0.0)
    yaw = add(g.pure(MATH, "RadiansToDegrees", [("A", "real", ang)]), 90.0)
    rot = g.pure(MATH, "MakeRotator", [("Roll", "float", 0.0), ("Pitch", "float", 0.0), ("Yaw", "float", yaw)], ty="rotator")
    hunter = g.call(STATICS, "GetActorOfClass", t_hunt, [("ActorClass", "actorclass", HUNTER_CLASS)], outs=[("ReturnValue", "actor")])
    mv = g.call(ACTOR, "K2_SetActorLocationAndRotation", hunter.then, [("NewLocation", "vector", body), ("NewRotation", "rotator", rot),
               ("bSweep", "bool", False), ("bTeleport", "bool", True)], target=(hunter.o["ReturnValue"], "actor"))

    # its sight: from the lure, in a cone ahead, not through rocks
    lure = vadd(vadd(body, g.pure(MATH, "Multiply_VectorFloat", [("A", "vector", fwd), ("B", "real", LURE[0])], ty="vector")), vec(0.0, 0.0, LURE[1]))
    to_me = vsub(ploc(), lure)
    dist = g.pure(MATH, "VSize", [("A", "vector", to_me)])
    # how straight ahead of it you are: cos of the angle = (to_me . fwd) / |to_me| (Dot_VecVec doesn't paste in 5.5)
    bv = g._node(ns["K2"] + "K2Node_CallFunction", 'FunctionReference=(MemberParent="' + ns["C"](MATH) + '",MemberName="BreakVector")')
    bv.inp("InVec", "vector", to_me)
    along = add(g.mul(bv.out("X", "real"), g.mul(s_, -1.0)), g.pure(MATH, "Multiply_DoubleDouble", [("A", "real", bv.out("Y", "real")), ("B", "real", c)]))
    facing = g.pure(MATH, "Divide_DoubleDouble", [("A", "real", along), ("B", "real", g.pure(MATH, "FMax", [("A", "real", dist), ("B", "real", 1.0)]))])
    look = g.call(SYS, "LineTraceSingle", mv.then, [("Start", "vector", lure), ("End", "vector", ploc()), ("bIgnoreSelf", "bool", True)],
                  outs=[("OutHit", "hit"), ("ReturnValue", "bool")])
    hit_actor = g.pure(STATICS, "BreakHitResult", [("Hit", "hit", look.o["OutHit"])], out="HitActor", ty="actor")
    clear = OR(g.not_(look.o["ReturnValue"]), g.pure(MATH, "EqualEqual_ObjectObject", [("A", "object", hit_actor), ("B", "object", pawn())], ty="bool"))
    import math as _m
    in_light = AND(AND(less(dist, SIGHT_DIST), more(facing, _m.cos(_m.radians(SIGHT_CONE)))), clear)
    seen = AND(in_light, AND(playing, rested))
    held = g.pure(MATH, "SelectFloat", [("A", "real", add(g.get("SeenFor", "real"), dt)),
                                        ("B", "real", g.pure(MATH, "FMax", [("A", "real", sub(g.get("SeenFor", "real"), dt)), ("B", "real", 0.0)])),
                                        ("bPickA", "bool", seen)])
    st = g.set("SeenFor", "real", held, look.then)
    caught = AND(OR(more(g.get("SeenFor", "real"), CATCH_AFTER), less(dist, BUMP_DIST)), AND(playing, rested))
    yes, no = g.branch(caught, st.then)
    warn = AND(seen, more(g.now(), add(g.get("NoticeT", "real"), NOTICE_GAP)))
    n_yes, _ = g.branch(warn, no)
    b = g.set("NoticeT", "real", g.now(), n_yes).then
    b = g.call(STATICS, "SpawnSound2D", b, [("Sound", "sound", CH2("sting")), ("VolumeMultiplier", "float", 1.2)]).then
    b = g.set("WarpUntil", "real", add(g.now(), 0.5), b).then
    b = g.set("Toast", "string", NOTICE_LINE, b).then
    g.set("ToastTime", "real", g.now(), b)
    a = g.set("CatchT", "real", g.now(), yes).then
    a = g.set("SeenFor", "real", 0.0, a).then
    a = g.call(STATICS, "SpawnSound2D", a, [("Sound", "sound", ns["SND"]("growl")), ("VolumeMultiplier", "float", ns["VOL"]["growl"])]).then
    a = g.set("WarpUntil", "real", add(g.now(), 1.5), a).then
    a = g.call(ACTOR, "K2_SetActorLocation", a, [("NewLocation", "vector", vec(*CHECKPOINT)), ("bSweep", "bool", False), ("bTeleport", "bool", True)],
               target=(pawn(), "actor")).then
    a = g.set("Toast", "string", CAUGHT_LINE, a).then
    g.set("ToastTime", "real", g.now(), a)

    # the figure: at FIG_SPOTS[FigIdx], turned to face you; close in on it and it moves on
    g.row(-12000, 10400)
    idx = lambda: g.get("FigIdx", "int")
    spot = vec(*FIG_SPOTS[-1])
    for k in range(len(FIG_SPOTS) - 2, -1, -1):
        spot = g.pure(MATH, "SelectVector", [("A", "vector", vec(*FIG_SPOTS[k])), ("B", "vector", spot),
                      ("bPickA", "bool", g.pure(MATH, "EqualEqual_IntInt", [("A", "int", idx()), ("B", "int", k)], ty="bool"))], ty="vector")
    face = g.pure(MATH, "BreakRotator", [("InRot", "rotator", g.pure(MATH, "FindLookAtRotation", [("Start", "vector", spot), ("Target", "vector", ploc())], ty="rotator"))],
                  out="Yaw", ty="float")
    frot = g.pure(MATH, "MakeRotator", [("Roll", "float", 0.0), ("Pitch", "float", 0.0), ("Yaw", "float", face)], ty="rotator")
    fig = g.call(STATICS, "GetActorOfClass", t_fig, [("ActorClass", "actorclass", FIG_CLASS)], outs=[("ReturnValue", "actor")])
    fm = g.call(ACTOR, "K2_SetActorLocationAndRotation", fig.then, [("NewLocation", "vector", spot), ("NewRotation", "rotator", frot),
                ("bSweep", "bool", False), ("bTeleport", "bool", True)], target=(fig.o["ReturnValue"], "actor"))
    close = AND(less(g.pure(MATH, "VSize", [("A", "vector", vsub(spot, ploc()))]), FIG_NEAR),
                AND(playing, g.pure(MATH, "Less_IntInt", [("A", "int", idx()), ("B", "int", len(FIG_SPOTS) - 1)], ty="bool")))
    on, _ = g.branch(close, fm.then)
    on = g.set("FigIdx", "int", g.pure(MATH, "Add_IntInt", [("A", "int", idx()), ("B", "int", 1)], ty="int"), on).then
    g.call(STATICS, "SpawnSound2D", on, [("Sound", "sound", CH2("whisper")), ("VolumeMultiplier", "float", 0.6)])


graph = ns["hud_graph"]()
hunter_logic(graph)
out = graph.text()
import re
multi = [m.group(1) for m in re.finditer(r'Direction="EGPD_Output",PinType\.PinCategory="exec"[^\n]*?LinkedTo=\(([^)]*)\)', out)
         if len([x for x in m.group(1).split(",") if x.strip()]) > 1]
if multi:
    sys.exit(f"exec output wired to more than one node: {multi[:3]}")
sys.stdout.reconfigure(encoding="utf-8")
print(out)
