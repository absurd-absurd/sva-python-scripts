"""MARROW Chapter 2: the red-lit figure as a real lure, and the HUD variables the new hunter and figure use.

Run in the Unreal editor after lakebed_level.py (and hunter_rig.py). Safe to run again.
  - BP_Ch2Figure: a StaticMeshActor class, so the HUD can find the one figure (GetActorOfClass)
  - ONE figure ("Figure", lb_figure in M_Ch2_Figure: it dissolves when you come within ~9 m) with its red
    rim light attached behind it, in place of the four fixed copies lakebed_level.py placed
  - the HUD (tools/make_ch2_hud.py) moves it: whenever you get close it is gone, and it stands again further
    on, turned toward you; one of its spots is in the middle of the hunter's ring, to draw you in
  - BP_Ch2HUD variables: FigIdx (where the figure stands now), SeenFor (how long the hunter's light has had you)
"""
import unreal

BPL = unreal.BlueprintEditorLibrary
lib = unreal.EditorAssetLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
PATH = "/Game/Chapter2/Blueprints/BP_Ch2Figure"

if lib.does_asset_exist(PATH):
    bp = unreal.load_asset(PATH)
else:
    bp = BPL.create_blueprint_asset_with_parent(PATH, unreal.StaticMeshActor)
    BPL.compile_blueprint(bp)
    lib.save_loaded_asset(bp, False)
cls = BPL.generated_class(bp)

old = [a for a in actors.get_all_level_actors() if a.get_actor_label().startswith("Figure")]
labels = [a.get_actor_label() for a in old]
first = "Figure_0" if "Figure_0" in labels else "Figure"            # fresh from lakebed_level.py, or a re-run
src = next(a for a in old if a.get_actor_label() == first)
mesh = src.static_mesh_component.static_mesh
mat = src.static_mesh_component.get_material(0)
loc, rot = src.get_actor_location(), src.get_actor_rotation()
light = next(a for a in old if a.get_actor_label() in ("Figure_0_Light", "Figure_Light"))
light.detach_from_actor(unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD)
for a in old:
    if a is not light:
        actors.destroy_actor(a)

fig = actors.spawn_actor_from_class(cls, loc, rot)
fig.set_actor_label("Figure")
fig.tags = ["ch2", "Story"]
c = fig.static_mesh_component
c.set_mobility(unreal.ComponentMobility.MOVABLE)
c.set_static_mesh(mesh)
c.set_material(0, mat)
c.set_collision_profile_name("NoCollision")
light.set_actor_label("Figure_Light")
light.point_light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
light.attach_to_actor(fig, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
light.set_actor_relative_location(unreal.Vector(-120.0, 0.0, 150.0), False, False)   # behind it, a red rim (as lakebed_level placed it)

# the HUD's new variables
hud = unreal.load_asset("/Game/Chapter2/Blueprints/BP_Ch2HUD")
BPL.compile_blueprint(hud)
cdo = unreal.get_default_object(BPL.generated_class(hud))
for name, kind in (("FigIdx", "int"), ("SeenFor", "real")):
    try:
        cdo.get_editor_property(name)
        continue
    except Exception:
        pass
    BPL.add_member_variable(hud, name, BPL.get_basic_type_by_name(kind))
BPL.compile_blueprint(hud)
lib.save_loaded_asset(hud, False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("figure:", fig.get_actor_location(), "light at", light.get_actor_location())
