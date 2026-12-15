# MARROW Chapter 2: Production plan

Due **December 14** (show December 15). Status as of **December 14**.
Status: **Done** = built and checked in the game · **Review** = built, waiting for your look · **To do**

## Milestone 1: December 1 (lakebed, look, fish, creature models)
| Task | Area | Priority | Status |
|---|---|---|---|
| Lakebed gully from the dock to the basin (Maya + scatter tool) | Maya | Must | Done |
| Sand/silt/clay ground, rock walls, rubble, sunken trees | Maya / Unreal | Must | Done |
| Heavy slow walk underwater | Unreal | Must | Done |
| Underwater look: murk, caustics, light shafts, silt | Unreal | Must | Done |
| Exposure a little brighter (after the bloom cut) | Unreal | Should | Review (Dec 1) |
| Bubbles redone: seep crater, bursts of tiny bubbles, a few big flat ones | Maya / Unreal | Should | Review (Dec 1) |
| Fish schools milling in rings | Maya / Unreal | Must | Done |
| Hunter model (eel body, jaw, lure stalk) | Maya | Must | Done |
| Hunter made realistic: one smooth eel body, heavy skull, open hinged jaw with fangs, milky eyes, gills, fins, glowing belly dots, whip lure | Maya | Should | Review (Dec 1) |
| Breather model rebuilt: plates, spines, ribs, buried head, gills | Maya | Must | Review (Dec 1); Dec 8: pale white skin bulges + spines fixed (rock texture like the plates) |

## Milestone 2: December 8 (creatures move, hunter AI, clue trail)
| Task | Area | Priority | Status |
|---|---|---|---|
| Hunter swims (S-wave down its body as it circles) | Unreal | Must | Done (Dec 14: real Maya rig, 14 joints, 2 s swim loop, skeletal mesh moved round its ring by the HUD) |
| Hunter catches you, back to the checkpoint | Unreal HUD | Must | Done |
| Hunter "light notices you" warning before the catch | Unreal HUD | Must | Done (Dec 14: real sight, a cone ahead of its lure, blocked by rocks; caught after 1.4 s in its light; tested in PIE) |
| Bigger lure bulbs (hunter, breather), brighter sunken lanterns | Maya / Unreal | Should | Review (Dec 1); Dec 8: bulbs now really glow (new M_Ch2_Bulb), breather bulb lowered to ~8 m + smaller |
| Clue props rebuilt for realism: handbag (glasses, key tag), 1974 case + tripod + jars, watch on a split stone, Mom's coat | Maya | Must | Review (Dec 1) |
| Scatter and sunken trees kept clear of the clue props | Maya | Must | Done |
| Red-lit figure that fades as you get near | Unreal | Must | Done; Dec 14: one figure that moves on ahead as a lure, into the hunter's circle, with a whisper |
| Clue texts + STORY.md Chapter 2 (draft) | Story | Must | Review: your read-through |
| Restyled downloaded fish | Unreal | Stretch | To do |

## Milestone 3: December 14 (ending, sound, build, playtest)
| Task | Area | Priority | Status |
|---|---|---|---|
| Breather breathing (WPO) + rattle sound | Unreal | Must | Done |
| Ending: last page, "That's not her handwriting.", card, final postcard shot | Unreal HUD | Must | Done (key-tested Dec 1) |
| Underwater sound: rumble, breathing, hunter clicks | Sound | Must | Done; Dec 14 sound design: silt steps, Cas's breathing + bubbles, score, current, sting, whisper (replacing Ch1's wind/insects/wood steps) |
| Both chapters as one game (menu keys 2 / 1, Ch1 ending into Ch2, Ch2 ending to the main title) | Unreal HUD | Should | Done (Dec 14, menu keys tested in PIE) |
| Full playtest with keys (title, opening, reading, catch, ending) | Test | Must | Done (Dec 1, by script); your own playthrough next |
| Windows .exe in a GitHub release | Build | Must | Dec 14: Shipping build of both chapters |
| README recording (gameplay video) | Docs | Must | To do |

## Bug and issue log
| Issue | Status |
|---|---|
| "All of the bubbles look really bad" (straight bead strings) | Redone Dec 1, review |
| Scatter branch lay through Mom's handbag | Fixed Dec 1 |
| Case lid faced the player and hid the inside | Fixed Dec 1 |
| Coat sleeves came out as separate lumps | Fixed Dec 1 |
| Scene a bit dark after the bloom cut | Exposure 7.3 to 7.8, review |
| Red-lit ledge underside | To check |
| Moving things measured from the middle of their bounds, not their pivot: bubbles drew 3-9 m up, hunter spun on the spot | Fixed Dec 1 |
| Opening: Mom's poster covered "So I'm going in." | Fixed Dec 1 |
| Last page: "- mom" fell off the bottom of the paper | Fixed Dec 1 |
| Objects (bag, watch) read on a paper scrap, like notes | Fixed Dec 1: short description on the dark screen (your pick) |
| Hunter never affected you: its 9 m ring sat beside the path | Fixed Dec 1: 6 m ring across the path, faster; warning at 10 m, catch at 4 m |
| Some lanterns collided with other objects | Fixed Dec 1: lanterns keep clear of trees, rubble and the scatter |
