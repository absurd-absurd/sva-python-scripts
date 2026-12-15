# MARROW Chapter 2: Under the Lake

## Download and play (Windows only)

MARROW runs on **64-bit Windows 10 or 11** only. There is no Mac or Linux version.
**Both chapters are one game now:** it starts on Chapter 1 (the motel and the lake), and Chapter 1's ending goes
on into Chapter 2 (under the lake). Build of **December 14, 2026**.

1. Download **[MARROW_2026-12-14.zip](https://github.com/absurd-absurd/sva-python-scripts/releases/download/marrow-2026-12-14/MARROW_2026-12-14.zip)**, or find it on the
   [Releases page](https://github.com/absurd-absurd/sva-python-scripts/releases/tag/marrow-2026-12-14).
2. Right-click the zip and choose **Extract All...** (the game won't run from inside the zip).
3. Open the extracted **`MARROW`** folder and double-click **`RP1_Horror.exe`** (the name is the Unreal project's).
4. If Windows says "Windows protected your PC", click **More info**, then **Run anyway** (the game isn't signed).
5. On the title screen press **E** to start Chapter 1, or **2** to go straight to **Chapter 2** (on Chapter 2's
   title, **1** goes back). **Headphones recommended.**

**Controls:** W A S D walk (slowly in Chapter 2: you're on the bottom of a lake), mouse look, Space jump,
**E** examine / read, **F** flashlight, **Esc** or **P** pause. It opens in a normal window you can
resize, maximize or close.

**How Chapter 2 plays:** follow the red lanterns down the gully. Look at things with **E**:
Mom's bag, the 1974 researchers' case, Freedman's watch, and at the very bottom Mom's coat (the last page
won't open until you've found the watch). A figure in a long coat, lit red, keeps standing further on; it isn't
always where you should go. Halfway down, the hunter swims a circle across the gully. It sees only with the red
light on its lure, ahead of it: if that light finds you, Cas warns you; stay in it and it has you, and you wake
back up the gully. Keep behind it, or put a rock or a sunken tree between you and the light. The ending plays when
you read the page on the coat, then it goes back to the main title.

You need a DirectX 12 graphics card, about 1.5 GB of free space, and 8 GB of memory or more.

## Gameplay video

Watch a playthrough of Chapter 2 on YouTube (3:19, December 14 build): **[MARROW Chapter 2 gameplay](https://youtu.be/Wllllu7mIFs)**

[![MARROW Chapter 2 gameplay video](https://img.youtube.com/vi/Wllllu7mIFs/hqdefault.jpg)](https://youtu.be/Wllllu7mIFs)

## About

Research Project 2. A prequel to MARROW (Research Project 1): you play Cas, on October 17, 2001,
walking the bottom of Black Hollow Lake to find her mother. Same Unreal project as Chapter 1
(`Documents/Unreal Projects/RP1_Horror`), its own map: `/Game/Chapter2/Maps/Lakebed`.

**Status (2026-12-14):** finished and playable from start to end, and joined to Chapter 1 as one game. It was play-tested with the keys
(title, opening, reading, the locked last page, the hunter's warning and catch, the ending back to the
title). What's done and what's left: [PRODUCTION_PLAN.md](PRODUCTION_PLAN.md).

## What I set out to do
The proposal (Nov 23) was a short prequel chapter for MARROW: play Cas the night she went into
the lake, walk (not swim) along the lakebed following red lanterns, find her mother's things and
the 1974 researchers' gear, and slip past sea creatures that can catch you. The ending would tie back
to Chapter 1's opening: something comes out of the lake wearing Cas, and the "i miss you bug" postcard
gets written. The plan was the lakebed built with my midterm scatter tool, an underwater look, one main
creature modeled, rigged and animated in Maya, downloaded fish restyled to the PS2 look, and a Windows build.

## How it changed from the proposal, and why
- **The rig came last, not first.** For most of the three weeks the hunter swam with a wave made in a
  material (vertex offset), the fallback the proposal named if rigging ran long, so I could put my time into
  how the creatures look. On the last day the hunter got a real Maya skeleton and swim cycle. The thing in the
  basin still breathes with the material: it's huge and slow, and the material version looks the same.
- **Fish modeled in Maya instead of downloaded.** Downloaded fish looked out of place next to
  everything else, which is built by script. Small perch-like fish built in the same Maya script, in
  schools that circle in rings, matched the rest and needed no restyling.
- **The hunter follows a set path instead of hunting you down.** It circles across the gully. A creature
  that chases you is hard to make fair in a slow-walking game. With a set path you can watch it and time your
  way past, which is the tension I wanted. First it went by distance alone; now it really sees, with its lure
  light, so hiding behind rocks works.
- **The red figure became a real lure**, moving on ahead of you instead of four fixed figures fading out,
  and one of its spots leads you into the hunter's circle.
- **Both chapters became one game**, so you can play straight through: Chapter 1, then the night it began.
- **A second creature was added:** the huge breathing thing in the basin, with its own red lure.
- **Objects read differently from notes.** The first pass showed the bag and the watch on a paper
  scrap like a note. After playing it, I changed them to a short description on the dark screen.
  Only real papers show handwriting.

## What I learned
- **Building a whole level from code.** The lakebed (ground, walls, rubble, trees, plants, props,
  creatures) is one rerunnable Maya script, and my midterm scatter tool is called from it like a
  library. Changing a number and rebuilding beat hand-placing thousands of objects.
- **What Unreal's Python can't do, and the ways around it.** Python can't wire a material's vertex
  offset. So I copied a material from Chapter 1 that I had wired by hand, and edited its code node.
  Copies of that material then lost their glow. The fix was a fresh material built just for the bulbs.
- **Checking in the running game, not the editor.** A collision setting that looked right in the
  editor was gone in Play mode. Moving things were measured from the middle of their bounds, not
  their pivot, so the bubbles drew 3–9 m too high. Editor screenshots smear moving things into
  streaks. I only caught these by testing in Play mode.
- **Reusing Chapter 1** (its interaction system, PS2 look and tools) for a new chapter without breaking
  it: Chapter 2's assets live in their own folder, and Chapter 1's settings are copied in as plain values.
- **Making the scripts run on another computer.** My professor's pull request made the Maya and Python
  steps run on a Mac. I tested it on my PC before merging: same results.
- **Rigging for a game engine:** a joint chain, binding with weights set by code (rigid head, body
  bending behind it), a swim cycle whose first and last frames match, then a skeletal mesh in Unreal whose
  materials must be allowed on skeletal meshes. The actor is moved by the game while the bones animate on top.
- **Debugging a pasted Blueprint:** the sight cone didn't work, though my own trace was clear. Copying the
  live graph back out and comparing it with what I generated showed one node (`Dot_VecVec`) had been dropped
  on paste in Unreal 5.5; the same math from plain multiply and add nodes works.
- **Feedback rounds:** "the bubbles look really bad", "I'm not seeing the hunter affect me at all",
  "weird white spots". Each one turned into a specific fix (see the bug log in the plan).

## What doesn't work yet
- **The hunter doesn't really hunt.** It never chases you: it swims the same circle whatever you do. Its light can
  find you and catch you, but it doesn't turn toward you, follow you, or search for you once you hide, so in play
  it reads more as an obstacle to time your way past than a predator. Making it hunt (leave its circle, follow
  where it last saw you, give up and go back) is the first thing on the list below.
- Weeds count as cover for the hunter's light, like rocks (it's a line test, and the weeds have collision).
- The thing in the basin has no bones, only the material breathing.
- After joining the chapters I tested the menu keys both ways in the editor; the endings use the same
  level-load step as before with the new level names, but I haven't played both chapters straight through
  in the packaged game.
- The game is Windows only. The scripts rebuild on a Mac, but the Unreal steps and the build don't.
- All of Chapter 2's sounds are made in code (numpy), not recorded.
- The .exe still carries the Unreal project's name, `RP1_Horror.exe`.

## What I'd do next
- Let the hunter leave its circle: turn toward the last place its light saw you, search, then go back.
- Rig and animate the thing in the basin, and give the fish a real swim.
- Record real sounds (water, silt, breathing in a bath) to replace the synthesised ones.
- A proper chapter select screen with a picture for each chapter.
- Possibly a VR version: walking the lakebed in a headset would suit the slow, heavy movement.

## What's in it
- **The lakebed** (Maya, `maya/make_lakebed.py`): a winding gully from under the old dock (8.5 m down)
  to a drop-off and a deep basin (30 m). Sand floor curving up into clay and layered-rock walls, rock
  slabs and rubble, sunken trees, rocks, boulders and plants placed with the **MIDTERM scatter tool**
  (called from the script), plants only as deep as light reaches.
- **Underwater look** (`unreal/lakebed_level.py`): Chapter 1's PS2 screen, green murk that thickens
  with depth, rippling light from the surface, light shafts, silt specks, slow heavy walking
  (`unreal/heavy_walk.py`).
- **Things that move** (one material, `M_Ch2_Sway`, measured from each actor's own pivot): plants
  sway from their roots, silt drifts, bubbles rise in bursts from seep holes, fish schools mill in rings,
  the thing in the basin breathes.
- **The hunter, rigged** (`maya/rig_hunter.py`, `unreal/hunter_rig.py`): a 14-joint spine in Maya, a smooth bind
  (the skull, jaw and lure ride on the head joint, the body bends behind it) and a 2-second swim cycle, a wave
  running down to the tail that loops without a hitch. In Unreal it is a skeletal mesh playing that swim, moved
  round its ring by the HUD every frame with its nose the way it swims, a red light on its lure and its clicking
  travelling with it.
- **The hunter really sees** (`tools/make_ch2_hud.py`): only with its lure light. You have to be ahead of it
  (within 38 degrees of its nose), within 14 m, with nothing in between: a line from the lure to you, so a rock,
  a sunken tree or the bank hides you. When the light finds you there's a sting and Cas warns herself; held in
  it for 1.4 s it has you (back to the checkpoint); out of it, the count drains away. Swim right into it and
  it has you anyway.
- **The props are built like the real things** (`maya/ch2_props.py`): Mom's leather shoulder bag with
  its flap, turn-lock, torn strap, her glasses and the green ROOM 104 key tag; the 1974 aluminium case
  open on its hinge with foam, latches and handle, a folded survey tripod and labelled jars; Freedman's
  watch (hands at ten past eleven) on a split flat stone; Mom's long wool coat lying open. Sunken trees
  and the scatter keep clear of them.
- **The story** (`maya/ch2_props.py`, `clues.json`, `unreal/place_clues2.py`): Mom's handbag, the
  1974 researchers' case and log page, Freedman's watch, Mom's coat and the last page.
- **The red-lit figure is a lure** (`unreal/lure_figure.py`, the HUD): one figure in a long coat that keeps
  going on ahead. It dissolves as you come near, whispers, and stands again further on, turned toward you. Its
  second spot is the middle of the hunter's circle: the lake drawing you into the hunter's light.
- **Chapter 2's HUD** (`tools/make_ch2_hud.py`, pasted into `BP_Ch2HUD`): Chapter 1's interaction
  system (E to read, papers in the right handwriting, the flashlight, title screen, opening, pause,
  ending) with Chapter 2's words, plus the hunter and the figure.
- **Sound design** (`tools/make_ch2_sounds.py`, all made with numpy; `unreal/place_sounds2.py`): footsteps
  in silt (a soft heavy thump, grit, silt settling), Cas's own breathing muffled as through water, each breath
  out a burst of bubbles, a low score (a drone on D, a slow sour cluster above it, a far-off moan), the current
  moving past, the deep-water rumble, the thing in the basin breathing, the hunter's clicking, a sting when its
  light finds you, and the figure's whisper. Chapter 1's wind, insects and wood/grass steps are swapped out.
- **One game** (`unreal/join_chapters.py`, both HUD generators): each title menu has the other chapter
  (keys 2 and 1), Chapter 1's ending goes on into Chapter 2, Chapter 2's ending back to the main title.

## How to rebuild it
1. `mayapy maya/make_lakebed.py` (via `maya.standalone`; about 1.5 minutes)
   and `mayapy maya/rig_hunter.py` (the rigged hunter; about 10 seconds)
2. `python tools/make_ch2_sounds.py` (the sounds, into `export/sounds`)
3. In Unreal, with `RESEARCH_PROJECT_1/tools/ue_send.py <file>`, in order:
   `unreal/lakebed_level.py`, `unreal/heavy_walk.py`, `unreal/place_start.py`,
   `unreal/place_clues2.py`, `unreal/ch2_ui.py`, `unreal/hunter_rig.py`, `unreal/place_sounds2.py`,
   `unreal/lure_figure.py`, `unreal/join_chapters.py`
4. HUD logic: `python tools/make_ch2_hud.py > hud_ch2.txt`, open `BP_Ch2HUD`'s Event Graph,
   select all, delete, paste, compile. The same for Chapter 1 (`RESEARCH_PROJECT_1/tools/make_interact_nodes.py`
   into `BP_HorrorHUD`), which now has the Chapter 2 menu item and its ending going on into Chapter 2.
5. Build: RunUAT BuildCookRun, `-clientconfig=Shipping`, `-map=/Game/Horror/Maps/MotelLake+/Game/Chapter2/Maps/Lakebed`
   (the game starts on MotelLake, the project's default map).

### On a Mac
The Maya and Python steps also run on a Mac (Unreal steps stay on the Windows PC with the project).
The scripts find the repo from where they are, so no paths to change.
- Lakebed: `/Applications/Autodesk/maya2027/Maya.app/Contents/bin/mayapy RESEARCH_PROJECT_2/maya/make_lakebed.py`
  from the repo folder (about 20 seconds; tested 2026-12-01, the exports match the Windows ones).
- Python tools need Pillow and numpy: `pip install pillow numpy`.
- Fonts: Arial, Georgia, Courier New and Times New Roman come with macOS (`RESEARCH_PROJECT_1/tools/winfonts.py`
  finds them). Century Gothic does not: for `make_ch2_hud.py`, open Font Book, search "Century Gothic" and
  click Download.
- `make_ch2_card.py` needs Chapter 1's `export/` pictures, which are not in git: copy them over or run it on the PC.

## Recording
Watch a playthrough of Chapter 2 on YouTube (3:19, December 14 build): **[MARROW Chapter 2 gameplay](https://youtu.be/Wllllu7mIFs)**

[![MARROW Chapter 2 gameplay video](https://img.youtube.com/vi/Wllllu7mIFs/hqdefault.jpg)](https://youtu.be/Wllllu7mIFs)
