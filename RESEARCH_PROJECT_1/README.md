# Research Project 1: MARROW, a low-poly horror game in Unreal

## Download and play (Windows only)

MARROW runs on **64-bit Windows 10 or 11** only. There is no Mac or Linux version.

1. Download **[MARROW_Final_2026-11-22.zip](https://github.com/absurd-absurd/sva-python-scripts/releases/download/marrow-v1.0/MARROW_Final_2026-11-22.zip)** (about 540 MB), or find it on the
   [Releases page](https://github.com/absurd-absurd/sva-python-scripts/releases/tag/marrow-v1.0).
2. Right-click the zip and choose **Extract All...** (the game won't run from inside the zip).
3. Open the extracted **`MARROW`** folder and double-click **`RP1_Horror.exe`**.
4. If Windows says "Windows protected your PC", click **More info**, then **Run anyway** (the game isn't signed).
5. On the title screen press **E** to start. **Headphones recommended.**

**Controls:** W A S D walk, mouse look, Shift run, Space jump, **E** examine / read / open, **F** flashlight,
**M** map, **Esc** or **P** pause. The game opens in a normal window you can resize, maximize or close.

Stuck, or something not working? See the **[player support page](SUPPORT.md)**: hints for every area and
fixes for common problems.

You need a DirectX 12 graphics card, about 1 GB of free space, and 8 GB of memory or more.

**Newer build, both chapters in one game (December 14, 2026):**
[MARROW_2026-12-14.zip](https://github.com/absurd-absurd/sva-python-scripts/releases/tag/marrow-2026-12-14). Chapter 1's
ending goes on into Chapter 2 (Research Project 2, [RESEARCH_PROJECT_2](../RESEARCH_PROJECT_2/README.md)), and
**2** on the title screen jumps straight to it.

## Gameplay video

Watch a playthrough of MARROW on YouTube: **[MARROW gameplay](https://youtu.be/lb3NeSzsPp0)**

[![MARROW gameplay video](https://img.youtube.com/vi/lb3NeSzsPp0/hqdefault.jpg)](https://youtu.be/lb3NeSzsPp0)

## The project

The production plan (schedule, what got done, open bugs) is in [PRODUCTION_PLAN.md](PRODUCTION_PLAN.md).
The game was built in Unreal Engine 5.5 from Python scripts (Maya and Unreal) in this folder.
The rest of this page is what I made, how it changed from the proposal and why, what I learned, what doesn't
work yet and what I'd do next, then the original proposal.

## What I made

A finished, packaged PS2-style horror game. You arrive at the Marrow Falls Motel at night looking for Cas, a year
after she went missing. You search Room 104, the office and the other rooms, then go out the back gate, through the
woods past a hunter's shack, a rusted car and a lookout tower you can climb, to the lake with its boathouse, cabins
and dock. The clue trail is Cas's pages, keys and notes. Some of the pages are in the wrong hand: the lake writing
as her. The picture warps more and more as you go, the rattle follows you, and the ending is on the dock:
"this isn't Cas.", then one year later.
Almost everything is built by Python: the motel, the woods (with my midterm scatter tool), the lake and every
structure in Maya; the level, materials, textures, lights and sound placement in Unreal; even the HUD's Blueprint
graph (E to read, the reading screen, the flashlight, title, opening, pause, ending), which a script writes as
nodes that I paste into the Blueprint.

## How it changed from the proposal, and why

- **The look went from PS1 to PS2.** My first post-process was 240 rows with heavy colour banding. When I
  compared it with my references (Silent Hill 2's fog) it looked a console generation too old, so I raised it
  to 448 rows, softened the dither and added real (small, blurry) textures from ambientCG.
- **"Almost night" instead of full dark or day.** My first night was too dark to see anything I'd built, and a
  foggy day test didn't feel right, so it's dusk-blue fog with a flashlight and pools of red light. Red light became the game's theme
  (the neon sign, lanterns, the dock light), which led straight into Chapter 2's red lures.
- **The story was locked before the clues were written.** The proposal had keys, pages, newspapers and photos.
  Once I wrote the story (STORY.md), the clues became mostly Cas's handwriting, and the twist is pages in the
  wrong hand. Everything is read on paper: no voice-over, and in the end I switched the journal (Tab) off:
  the pages themselves were enough.
- **The rattle is placed, not driven by standing still.** The proposal had it come closer when you linger.
  I made it come at random intervals through the woods, after each wrong-hand page and as a growing loop on the
  dock. That's easier to pace, and every rattle means something.
- **The ending wasn't decided in the proposal.** It became the last page by the red lantern at the end of the
  dock, Cas's boots by the water, "this isn't Cas.", and one year later Bug's own MISSING poster on the payphone.
- **More than the smallest version:** all four structures from the proposal (shack, car, tower, boathouse) plus
  three cabins, six motel rooms each with its own story, the office, birds and bugs. Cut for time: the twig
  figures along the trail, a covered bridge, and a settings menu.

## What I learned

- **Scripting Unreal from outside.** Sending Python to the running editor (remote execution) to build the whole
  level, and rebuilding it from scratch whenever something changed instead of fixing things by hand.
- **Maya to Unreal for real:** Maya's y-up becomes Unreal's z-up (x, y, z -> x, z, y), checked against a baked mesh
  to 0.001 cm, so the scatter tool's woods land in exactly the right places.
- **Writing shaders as code.** The PS2 screen (low resolution, colour levels, ordered dither, grain) and the
  vertex wobble are HLSL in material Custom nodes. Where Unreal's Python can't reach (it can't wire World Position
  Offset), I wired one connection by hand and scripted the rest.
- **Blueprints from Python.** Writing the HUD's whole event graph (thousands of nodes) as paste text from a
  generator, and checking it (an output wired twice silently ran the last good version).
- **Fear from sound and light:** footsteps per surface, the dock going silent but for the rattle, the
  flashlight flickering and dimming, the screen warp building up toward the end.
- **Play-testing:** each round of feedback ("too dark", "blocky and ugly sign", "the forest is still alive",
  "clicking the letters does nothing") became a specific fix, tracked in the production plan's bug log.
- **Packaging:** a Shipping .exe, a release on GitHub, and keeping logs and personal paths out of the zip.

## What doesn't work yet

- The flashlight doesn't flicker harder when the creature is near, and its "hit" jolt after a cut-out isn't visible.
- There's no settings menu (brightness, mouse sensitivity, volume).
- A grey-box car near the office is still a placeholder.
- It's Windows only, and the .exe is named after the Unreal project (`RP1_Horror.exe`).
- In the editor, test games sometimes close by themselves a few seconds after Play starts (cause unknown).

## What I'd do next

- A settings menu, and the flashlight and red lights reacting when the thing is close.
- The twig figures along the trail and the covered bridge.
- What I did do next: **Chapter 2** (Research Project 2), the night Cas went into the lake, now joined to this
  chapter as one game.
- Possibly a VR version: the slow walk through fog with a flashlight suits a headset.

## The project in one sentence

A short horror game in Unreal Engine 5.5 that looks and feels like a PS2 game, where you play as someone whose best friend went missing a year ago, and you go to the last place she was seen: a run-down roadside motel at the edge of dark woods along a still, black lake.

## The game

You arrive at the motel at night. Her room is still there. You search it and the motel for clues (a room key, torn diary pages, old newspaper clippings, photos), and each one points you farther out: past the motel, down a trail into the woods, to the lakeshore with its rotting dock and boarded-up cabins. You're hoping to find her at the end.

Along the way the woods aren't empty. You keep coming across structures that seem abandoned: a hunting shack with the door hanging open, a rusted car off the trail, a ranger's lookout tower, a boathouse on the water. Someone was here not that long ago. Some of them hold the next clue.

You never see what's out there. You only hear it: a noise in the trees, a dry rattle somewhere in the distance, closer when you stay too long in one place. It's enough to make the hair on your neck stand up and tell you you're not safe.

The look is PS2-era: low-poly models, blurry low-res textures, thick fog, a flashlight that only lights a few feet ahead. The woods are placed with my Maya scatter tool and brought into Unreal by a Python script.

## Why this one

After this project I'll be able to:

- take things I made in Maya into a game engine and script the Unreal editor with Python
- make basic gameplay in Blueprints (picking up clues, reading them, doors that need keys, an ending)
- get a specific art style on purpose: low-poly modeling, and a post-process effect that makes Unreal look like an old console instead of a modern one
- build fear with sound and lighting instead of a monster you can see

## What I'll show

The **game**: a packaged build you can play from the motel to the ending. The **tool**: a Maya export plus an Unreal Python script that rebuilds the scatter in Unreal (same objects, positions, rotations and scale), so I can change the woods in Maya and update them in Unreal.

## The three weeks

- **By Nov 10:** The motel blocked out (parking lot, a row of rooms, her room) and the trail and lakeshore blocked out behind it. Fog, darkness and a flashlight on the player. Low-poly dead trees and rocks modeled in Maya, and the script places them in Unreal in the right spots. I can walk from the motel to the lake.
- **By Nov 17:** Clues work: pick up a key, page, newspaper or photo, read it on screen, and a key opens the next locked door. The woods filled in with the scatter tool, with the trail kept clear. A first version of the PS2 look (low resolution, color banding, wobbly vertices). The dock and cabins at the lake, and the abandoned structures in the woods, each a simple low-poly model with a clue inside.
- **By Nov 23:** The sound that makes it scary: wind, footsteps, the lake lapping, and the noise and rattle in the distance that get closer when you linger. Lighting and fog tuned, a title screen, an ending at the lake, a packaged .exe, this README with how to play, and a recording.

## The smallest version that still counts

The motel and the lakeside woods, dark and foggy, with a flashlight; one abandoned structure on the way; three clues that lead you from her room to the lake; and the rattle in the distance. If the PS2 effect doesn't work, the fog, darkness and sound still carry the mood. If the import script doesn't work, I place the woods by hand and show what went wrong.

## The riskiest part

The PS2 look. Unreal is built to look modern and realistic, so getting the low-res, wobbly, dithered style means writing a post-process material I've never made. Second: the motel, the woods, the structures and the lake are a lot to build in three weeks. I'll keep the motel small (a few rooms you can enter), start with two or three structures in the woods, and add more only if there's time.

## The Maya scenes aren't in the repo

The Maya scene files (`maya/motel_scene.ma`, `maya/lake_scene.ma`, `maya/trail_scene.ma`) are built entirely by the scripts and are too big for GitHub (over 50 MB each), so they aren't committed. To rebuild them, run each script in Maya (or with `mayapy`):

- `maya/make_motel.py` builds the motel, the rooms, the office, the lot and the roadside, and saves `motel_scene.ma`.
- `maya/make_lake.py` builds the lake, the dock, the boathouse and the cabins, and saves `lake_scene.ma`.
- `maya/make_trail.py` builds the gate and fence, the shack, the tower and the overgrowth around the car, and saves `trail_scene.ma`.

Each one also writes the FBX files and the JSON that the Unreal scripts in `unreal/` import.
