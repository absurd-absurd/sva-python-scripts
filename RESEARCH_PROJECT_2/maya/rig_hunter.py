"""MARROW Chapter 2: the hunter, rigged and animated (a real skeleton, not the material wobble).

    mayapy RESEARCH_PROJECT_2/maya/rig_hunter.py      (needs maya.standalone; about 15 seconds)
    -> RESEARCH_PROJECT_2/export/lb_hunter_rig.fbx   (skeletal mesh + its looping swim)

The model is the same one make_lakebed.py builds (ch2_props.hunter_parts: eel body, skull, open jaw,
fangs, eyes, fins, belly lights, whip lure), built at the origin with its nose toward +x. Then:
  - a spine of SPINE joints from the snout to the tail tip (the head joint carries the skull, the jaw
    and the lure stalk, so they stay rigid; the body bends behind it)
  - a smooth bind, each point weighted to its nearest two joints along the body
  - one swim cycle of LOOP frames: a travelling S-wave from the neck to the tail (each joint turns side
    to side a little later than the one before it, more and more toward the tail), and a slow nod of the
    head so the lure bobs. The first and last frames match, so it loops without a hitch.
Unreal (unreal/hunter_rig.py) imports it as a skeletal mesh and plays the swim on a loop; the HUD
moves the whole hunter round its ring and turns it to face the way it swims.
"""
import math
import os

import maya.cmds as cmds
import maya.mel as mel

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "make_lakebed.py")
src = open(SRC, encoding="utf-8").read()
g = {"__name__": "rig_hunter", "__file__": SRC}
exec(compile(src[:src.rindex("\nbuild()")], SRC, "exec"), g)      # every helper, without building the lakebed

FPS = 30
LOOP = 60                     # frames in one swim cycle (2 s)
SPINE = [215, 150, 105, 60, 15, -30, -80, -130, -185, -240, -295, -350, -405, -450]   # joint x (cm), snout -> tail
HEAD_JOINTS = 3               # snout, skull, gill: the head moves as one
WAVE = 1.15                   # radians of phase between joints: about one full S along the body
SWING = 4.0                   # degrees of side-to-side at the neck, growing toward the tail ...
SWING_TAIL = 14.0             # ... to this much at the tail
NOD = 2.0                     # the head's slow nod (degrees), the lure bobbing with it


def build():
    cmds.file(new=True, force=True)
    cmds.currentUnit(time="ntsc")                                  # 30 fps
    for name, rgb in list(g["MATS"].items()) + list(g["BED_MATS"].items()) + list(g["CH2_MATS"].items()):
        g["material"](name, rgb)
    mesh = g["make_prop"]("lb_hunter_rig", g["hunter_parts"])

    # the spine (Maya: x forward, y up; a joint chain along x at the body's centre line)
    cmds.select(clear=True)
    joints = []
    for k, x in enumerate(SPINE):
        joints.append(cmds.joint(name=f"spine_{k:02d}", position=(x, 2.0, 0)))
    cmds.select(clear=True)

    # head joints carry the whole skull, jaw, teeth, eyes and lure: weight those points fully to the head
    skin = cmds.skinCluster(joints, mesh, toSelectedBones=True, bindMethod=0, maximumInfluences=2, dropoffRate=6.0,
                            normalizeWeights=1, name="hunter_skin")[0]
    n = cmds.polyEvaluate(mesh, vertex=True)
    xs = cmds.xform(f"{mesh}.vtx[*]", query=True, translation=True, worldSpace=True)[0::3]
    cmds.setAttr(skin + ".normalizeWeights", 0)
    cmds.skinPercent(skin, f"{mesh}.vtx[*]", transformValue=[(j, 0.0) for j in joints])
    head_x = SPINE[HEAD_JOINTS - 1] - 10
    for i, x in enumerate(xs):
        if x > head_x:
            cmds.skinPercent(skin, f"{mesh}.vtx[{i}]", transformValue=[(joints[1], 1.0)])
        else:                                                      # between the two nearest joints by x
            for k in range(1, len(SPINE)):
                if SPINE[k] <= x:
                    a, b = SPINE[k - 1], SPINE[k]
                    w = (x - b) / (a - b)
                    ja = joints[max(k - 1, HEAD_JOINTS - 1)]
                    cmds.skinPercent(skin, f"{mesh}.vtx[{i}]", transformValue=[(ja, w), (joints[k], 1.0 - w)])
                    break
            else:
                cmds.skinPercent(skin, f"{mesh}.vtx[{i}]", transformValue=[(joints[-1], 1.0)])
    cmds.setAttr(skin + ".normalizeWeights", 1)

    # the swim: a wave travelling down the body (side to side = turning about Maya's y, up)
    cmds.playbackOptions(minTime=0, maxTime=LOOP, animationStartTime=0, animationEndTime=LOOP)
    body = joints[HEAD_JOINTS - 1:]
    for f in range(0, LOOP + 1, 2):
        ph = 2 * math.pi * f / LOOP
        for k, j in enumerate(body):
            u = k / (len(body) - 1)
            amp = SWING + (SWING_TAIL - SWING) * u * u
            if k == 0:
                amp *= 0.5                                         # the neck barely moves
            cmds.setKeyframe(j, attribute="rotateY", time=f, value=amp * math.sin(ph - WAVE * k))
        cmds.setKeyframe(joints[0], attribute="rotateZ", time=f, value=NOD * math.sin(ph))
        # the head swings the opposite way to the neck a little, so the snout holds its line
        cmds.setKeyframe(joints[1], attribute="rotateY", time=f, value=-0.6 * SWING * math.sin(ph))
    cmds.keyTangent(joints, inTangentType="spline", outTangentType="spline")
    for j in joints:
        cmds.setInfinity(j, preInfinite="cycle", postInfinite="cycle")

    path = os.path.join(g["OUT"], "lb_hunter_rig.fbx").replace("\\", "/")
    cmds.select([joints[0], mesh])
    mel.eval("FBXResetExport")
    mel.eval("FBXExportSkins -v true")
    mel.eval("FBXExportShapes -v false")
    mel.eval("FBXExportBakeComplexAnimation -v true")
    mel.eval(f"FBXExportBakeComplexStart -v 0")
    mel.eval(f"FBXExportBakeComplexEnd -v {LOOP}")
    mel.eval("FBXExportBakeComplexStep -v 1")
    mel.eval(f'FBXExport -f "{path}" -s')
    print("hunter rig:", len(joints), "joints,", n, "points,", LOOP, "frames ->", path)


if __name__ == "__main__" or __name__ == "__console__":
    build()
