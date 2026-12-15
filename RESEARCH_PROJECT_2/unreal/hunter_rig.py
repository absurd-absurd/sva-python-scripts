"""MARROW Chapter 2: the rigged hunter (maya/rig_hunter.py -> export/lb_hunter_rig.fbx) in the Lakebed.

Run in the Unreal editor after lakebed_level.py and place_sounds2.py. Safe to run again.
  - imports the FBX as a skeletal mesh with its swim cycle (/Game/Chapter2/Hunter)
  - lets the hunter's materials (M_Ch2_Sway, M_Ch2_Bulb) draw on a skeletal mesh, and turns their
    material swim / orbit off for the hunter: the bones swim it now, and the HUD (tools/make_ch2_hud.py)
    moves it round its ring and turns it the way it swims, every frame
  - puts the hunter in the level ("Hunter", a SkeletalMeshActor playing the swim on a loop), with a red
    light on its lure and its clicking (snd_hunter) riding along with it
  - removes the old static hunter (lb_hunter, which turned with the material's Orbit)
"""
import json

import unreal

RP2 = r"C:/Users/fayth/sva-python-scripts/RESEARCH_PROJECT_2/"
DIR = "/Game/Chapter2/Hunter"
MATS = "/Game/Chapter2/Materials/"
LURE = (262.0, 0.0, 84.0)          # the lure bulb on the model (ch2_props.hunter_parts), cm from its pivot
lib = unreal.EditorAssetLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
data = json.load(open(RP2 + "export/sets_lakebed.json"))

# 1. the materials: allowed on skeletal meshes; no material swim on the hunter any more
for m in ("M_Ch2_Sway", "M_Ch2_Bulb"):
    mat = unreal.load_asset(MATS + m)
    if not mat.get_editor_property("used_with_skeletal_mesh"):
        mat.set_editor_property("used_with_skeletal_mesh", True)
        unreal.MaterialEditingLibrary.recompile_material(mat)
        lib.save_loaded_asset(mat, False)
slots = ("hunter_skin_mat", "hunter_belly_mat", "hunter_mouth_mat", "hunter_teeth_mat", "hunter_eye_mat",
         "hunter_fin_mat", "hunter_photo_mat", "hunter_lure_mat")
mis = {}
for s in slots:
    mi = unreal.load_asset(MATS + "MI_PS2_" + s)
    if mi is None:
        continue
    for p in ("Orbit", "Swim", "SwimHead"):
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(mi, p, 0.0)
    lib.save_loaded_asset(mi, False)
    mis[s] = mi

# 2. the skeletal mesh + its swim
ui = unreal.FbxImportUI()
ui.set_editor_property("import_mesh", True)
ui.set_editor_property("import_as_skeletal", True)
ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
ui.set_editor_property("import_animations", True)
ui.set_editor_property("import_materials", False)
ui.set_editor_property("import_textures", False)
ui.set_editor_property("create_physics_asset", False)
ui.skeletal_mesh_import_data.set_editor_property("import_morph_targets", False)
ui.anim_sequence_import_data.set_editor_property("animation_length", unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
t = unreal.AssetImportTask()
t.filename = RP2 + "export/lb_hunter_rig.fbx"
t.destination_path = DIR
t.destination_name = "SK_Hunter"
t.automated = True
t.replace_existing = True
t.options = ui
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
names = lib.list_assets(DIR, recursive=False)
mesh = unreal.load_asset(DIR + "/SK_Hunter")
anim = next(unreal.load_asset(a) for a in names if isinstance(unreal.load_asset(a), unreal.AnimSequence))
skm = list(mesh.get_editor_property("materials"))
for k, sm in enumerate(skm):
    mi = mis.get(str(sm.material_slot_name))
    if mi:
        sm.set_editor_property("material_interface", mi)
        skm[k] = sm
mesh.set_editor_property("materials", skm)
lib.save_loaded_asset(mesh, False)
lib.save_loaded_asset(anim, False)
print("hunter:", mesh.get_path_name(), anim.get_path_name(), anim.get_play_length(), "s,",
      [(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None) for s in skm])

# 3. in the level
for a in actors.get_all_level_actors():
    if a.get_actor_label() in ("lb_hunter", "Hunter", "Hunter_Light"):
        actors.destroy_actor(a)
cx, cy, cz = data["hunter"]
h = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(cx + 600.0, cy, cz), unreal.Rotator(0, 0, 90))
h.set_actor_label("Hunter")
h.tags = ["ch2", "Story", "Hunter"]
c = h.skeletal_mesh_component
c.set_skeletal_mesh_asset(mesh)
c.set_collision_profile_name("NoCollision")
c.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
play = unreal.SingleAnimationPlayData()
play.set_editor_property("anim_to_play", anim)
play.set_editor_property("saved_looping", True)
play.set_editor_property("saved_playing", True)
play.set_editor_property("saved_play_rate", 1.0)
c.set_editor_property("animation_data", play)
c.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
c.set_editor_property("bounds_scale", 2.0)
# the red light at its lure: what you see coming, and what it sees you by
l = actors.spawn_actor_from_class(unreal.PointLight, h.get_actor_location())
l.set_actor_label("Hunter_Light")
l.tags = ["ch2", "Story"]
lc = l.point_light_component
lc.set_mobility(unreal.ComponentMobility.MOVABLE)
lc.set_intensity(90.0)
lc.set_light_color(unreal.LinearColor(1.0, 0.05, 0.02, 1))
lc.set_attenuation_radius(700.0)
lc.set_cast_shadows(False)
l.attach_to_actor(h, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
l.set_actor_relative_location(unreal.Vector(*LURE), False, False)
for a in actors.get_all_level_actors():
    if a.get_actor_label() == "snd_hunter":                       # its clicking swims with it
        a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        a.attach_to_actor(h, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
        a.set_actor_relative_location(unreal.Vector(150, 0, 30), False, False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("Hunter placed at", h.get_actor_location())
