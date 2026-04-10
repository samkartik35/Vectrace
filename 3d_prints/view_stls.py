import bpy
import os

OUT_DIR = r"c:\Users\samka\OneDrive\Desktop\DAIDP\3d_prints"

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Import Base
base_path = os.path.join(OUT_DIR, "nodemcu_mpr121_base.stl")
if os.path.exists(base_path):
    bpy.ops.wm.stl_import(filepath=base_path, global_scale=0.001)

# Import Lid
lid_path = os.path.join(OUT_DIR, "nodemcu_mpr121_lid.stl")
if os.path.exists(lid_path):
    bpy.ops.wm.stl_import(filepath=lid_path, global_scale=0.001)
    # Move lid up for visibility
    if bpy.context.selected_objects:
        lid_obj = bpy.context.selected_objects[0]
        lid_obj.location.z += 0.025  # 25mm up

# Setup view
bpy.ops.object.select_all(action='SELECT')
bpy.ops.view3d.camera_to_view_selected()
