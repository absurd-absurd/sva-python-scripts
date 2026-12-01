# MARROW Chapter 2: Under the Lake

## Download and play (Windows only)

Chapter 2 runs on **64-bit Windows 10 or 11** only. There is no Mac or Linux version.
This is the **work-in-progress build of December 1, 2026** (final due December 14).

1. Download **[MARROW_Ch2_2026-12-01.zip](https://github.com/absurd-absurd/sva-python-scripts/releases/download/marrow-ch2-wip-2026-12-01/MARROW_Ch2_2026-12-01.zip)**, or find it on the
   [Releases page](https://github.com/absurd-absurd/sva-python-scripts/releases/tag/marrow-ch2-wip-2026-12-01).
2. Right-click the zip and choose **Extract All...** (the game won't run from inside the zip).
3. Open the extracted **`MARROW_Ch2`** folder and double-click **`RP1_Horror.exe`**
   (the name is the shared Unreal project's; it starts straight into Chapter 2).
4. If Windows says "Windows protected your PC", click **More info**, then **Run anyway** (the game isn't signed).
5. On the title screen press **E** to start, then **E** again after the opening. **Headphones recommended.**

**Controls:** W A S D walk (slowly: you're on the bottom of a lake), mouse look, Space jump,
**E** examine / read, **F** flashlight, **Esc** or **P** pause. It opens in a normal window you can
resize, maximize or close.

**How it plays:** follow the red lanterns down the gully. Look at things with **E**:
Mom's bag, the 1974 researchers' case, Freedman's watch, and at the very bottom Mom's coat (the last page
won't open until you've found the watch). Halfway down, something with a red light circles across the
path: when its light swings onto you, Cas warns you; get too close and it catches you and you wake back
up the gully. Watch where it is and slip past. The ending plays when you read the page on the coat, then
it goes back to the title.

You need a DirectX 12 graphics card, about 1 GB of free space, and 8 GB of memory or more.

## About

Research Project 2. A prequel to MARROW (Research Project 1): you play Cas, on October 17, 2001,
walking the bottom of Black Hollow Lake to find her mother. Same Unreal project as Chapter 1
(`Documents/Unreal Projects/RP1_Horror`), its own map: `/Game/Chapter2/Maps/Lakebed`.

**Status: second, detailed pass (2026-12-01).** Everything works and was play-tested with the keys
(title, opening, reading, the locked last page, the hunter's warning and catch, the ending back to the
title). The story texts are still a draft (see `../RESEARCH_PROJECT_1/STORY.md`, "Chapter 2").
What's done and what's left: [PRODUCTION_PLAN.md](PRODUCTION_PLAN.md).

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
  the hunter circles with an S-wave down its body, the thing in the basin breathes.
- **The props are built like the real things** (`maya/ch2_props.py`): Mom's leather shoulder bag with
  its flap, turn-lock, torn strap, her glasses and the green ROOM 104 key tag; the 1974 aluminium case
  open on its hinge with foam, latches and handle, a folded survey tripod and labelled jars; Freedman's
  watch (hands at ten past eleven) on a split flat stone; Mom's long wool coat lying open. Sunken trees
  and the scatter keep clear of them.
- **The story** (`maya/ch2_props.py`, `clues.json`, `unreal/place_clues2.py`): Mom's handbag, the
  1974 researchers' case and log page, Freedman's watch, Mom's coat and the last page; the red-lit
  figure that fades as you get near; the hunter (within ~8 m its light swings onto you and Cas warns
  herself; within ~4 m it catches you: back to the checkpoint).
- **Chapter 2's HUD** (`tools/make_ch2_hud.py`, pasted into `BP_Ch2HUD`): Chapter 1's interaction
  system (E to read, papers in the right handwriting, the flashlight, title screen, opening, pause,
  ending) with Chapter 2's words, plus the hunter's catch.
- **Sound** (`tools/make_ch2_sounds.py`, `unreal/place_sounds2.py`): the deep-water rumble, the
  breathing in the basin, the hunter's clicking.

## How to rebuild it
1. `mayapy maya/make_lakebed.py` (via `maya.standalone`; about 1.5 minutes)
2. In Unreal, with `RESEARCH_PROJECT_1/tools/ue_send.py <file>`, in order:
   `unreal/lakebed_level.py`, `unreal/heavy_walk.py`, `unreal/place_start.py`,
   `unreal/place_clues2.py`, `unreal/ch2_ui.py`, `unreal/place_sounds2.py`
3. HUD logic: `python tools/make_ch2_hud.py > hud_ch2.txt`, open `BP_Ch2HUD`'s Event Graph,
   select all, delete, paste, compile.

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
(to come)
