"""MARROW: both chapters as one game. Run once in the Unreal editor (safe to run again).

Adds the input action IA_Chapter (keys 1 and 2) to IMC_Default. With it, and the regenerated HUDs
(RESEARCH_PROJECT_1/tools/make_interact_nodes.py -> BP_HorrorHUD, tools/make_ch2_hud.py -> BP_Ch2HUD):
  - Chapter 1's title has "2  CHAPTER 2" (key 2 or a click) -> the Lakebed; Chapter 2's title has "1  CHAPTER 1" -> the motel
  - Chapter 1's ending goes on into Chapter 2 (its title), and Chapter 2's ending goes back to the main title
The game starts on Chapter 1 (GameDefaultMap MotelLake); the build cooks both maps (see README, "Build").
"""
import unreal

lib = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
INPUT_DIR = "/Game/FirstPerson/Input/Actions"
name = "IA_Chapter"
path = f"{INPUT_DIR}/{name}"
ia = unreal.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(name, INPUT_DIR, unreal.InputAction, unreal.InputAction_Factory())
ia.set_editor_property("value_type", unreal.InputActionValueType.BOOLEAN)
lib.save_loaded_asset(ia, False)
imc = unreal.load_asset("/Game/FirstPerson/Input/IMC_Default")
have = {(m.action.get_name() if m.action else "", str(m.key.get_editor_property("key_name"))) for m in imc.get_editor_property("mappings")}
for key in ("One", "Two"):
    if (name, key) not in have:
        k = unreal.Key()
        k.set_editor_property("key_name", key)
        imc.map_key(ia, k)
lib.save_loaded_asset(imc, False)
print("IA_Chapter ready:", sorted(str(m.key.get_editor_property("key_name")) for m in imc.get_editor_property("mappings") if m.action == ia))
