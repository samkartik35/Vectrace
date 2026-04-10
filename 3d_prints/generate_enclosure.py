"""
NodeMCU v3 + 2x MPR121 Brekaout — 3D Enclosure Generator
Run this in Blender's Scripting workspace (Ctrl+Alt+R or press "Run Script")
The script builds the full two-part enclosure (base + lid) and exports STL files.

Blender 3.0+ required.
"""

import bpy
import bmesh
from mathutils import Vector
import os

# ────────────────────────────────────────────────────────────────
#  PARAMETERS  (all in mm — Blender scene unit = 1 mm)
# ────────────────────────────────────────────────────────────────

# Component dimensions
NCU_L        = 58.0   # NodeMCU length (USB end → antenna end)
NCU_W        = 31.0   # NodeMCU width
NCU_H        = 13.0   # NodeMCU total height (PCB bottom → tallest component)
NCU_PCB_T    =  1.6   # PCB thickness
NCU_MH_SL    = 45.0   # mounting-hole span along length
NCU_MH_SW    = 22.5   # mounting-hole span along width
USB_W        =  9.0   # Micro-USB body width
USB_H        =  4.0   # Micro-USB body height

MPR_L        = 33.0   # MPR121 PCB length
MPR_W        = 19.0   # MPR121 PCB width
MPR_H        =  7.0   # MPR121 total height

# Case parameters
WALL         =  2.0
FLOOR_T      =  1.5
LID_T        =  1.8
GAP          =  0.5
SEP          =  4.0   # airgap between NodeMCU zone and MPR zone
POST_H       =  3.0   # standoff height
POST_OD      =  5.0   # standoff outer diameter
POST_ID      =  3.4   # standoff bore (M3)
WIRE_D       =  6.0   # wire-egress hole diameter
LIP_H        =  2.5   # lid retaining lip height
LIP_W        =  1.2   # lid lip wall thickness
LIP_CLR      =  0.15  # press-fit clearance

# ────────────────────────────────────────────────────────────────
#  DERIVED LAYOUT
# ────────────────────────────────────────────────────────────────
NCU_ZONE_W   = NCU_W  + 2*GAP
MPR_PAIR_X   = 2*MPR_L + 3*GAP
MPR_ZONE_W   = MPR_W  + 2*GAP

INNER_X      = max(NCU_L + 2*GAP, MPR_PAIR_X)
INNER_Y      = NCU_ZONE_W + SEP + MPR_ZONE_W
INNER_Z      = max(NCU_H, MPR_H) + POST_H

OUTER_X      = INNER_X + 2*WALL
OUTER_Y      = INNER_Y + 2*WALL

MPR_Y0       = NCU_ZONE_W + SEP
MPR1_X0, MPR1_Y0 = GAP,           MPR_Y0 + GAP
MPR2_X0, MPR2_Y0 = GAP + MPR_L + GAP, MPR_Y0 + GAP
NCU_X0, NCU_Y0   = GAP,           GAP

ncu_mx = (NCU_L - NCU_MH_SL) / 2
ncu_my = (NCU_W - NCU_MH_SW) / 2

print(f"Outer enclosure: {OUTER_X:.1f} × {OUTER_Y:.1f} × {FLOOR_T+INNER_Z+LID_T:.1f} mm")

# ────────────────────────────────────────────────────────────────
#  HELPER UTILITIES
# ────────────────────────────────────────────────────────────────

def mm(v):
    """Convert mm value to Blender units (0.001 to use metres, or 1 for mm scene)."""
    return v * 0.001   # metres — Blender default scene is in metres


def new_scene():
    """Clear the scene of mesh objects and set unit to mm."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    bpy.context.scene.unit_settings.system      = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 0.001  # 1 BU = 1 mm


def add_box(name, sx, sy, sz, ox=0, oy=0, oz=0):
    """Create a solid box mesh object (dimensions sx×sy×sz, origin at [ox,oy,oz] corner)."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (mm(sx), mm(sy), mm(sz))
    obj.location = (mm(ox + sx/2), mm(oy + sy/2), mm(oz + sz/2))
    bpy.ops.object.transform_apply(scale=True)
    return obj


def add_cylinder(name, d, h, cx=0, cy=0, cz=0):
    """Cylinder with centre-bottom at (cx, cy, cz)."""
    bpy.ops.mesh.primitive_cylinder_add(
        radius=mm(d/2), depth=mm(h),
        location=(mm(cx), mm(cy), mm(cz + h/2)),
        vertices=32)
    obj = bpy.context.active_object
    obj.name = name
    return obj


def boolean_op(target, cutter, operation='DIFFERENCE'):
    """Apply a boolean modifier (cutter is deleted after)."""
    mod = target.modifiers.new(name="Bool", type='BOOLEAN')
    mod.operation  = operation
    mod.object     = cutter
    mod.solver     = 'FAST'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def join_objects(objects, name):
    """Join a list of objects into one and rename it."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    bpy.context.active_object.name = name
    return bpy.context.active_object


def set_color(obj, r, g, b, a=1.0):
    mat = bpy.data.materials.new(obj.name + "_mat")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (r, g, b, a)
    mat.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = a
    if a < 1.0:
        mat.blend_method = 'BLEND'
    obj.data.materials.append(mat)


# ────────────────────────────────────────────────────────────────
#  BUILD BASE
# ────────────────────────────────────────────────────────────────

def build_base():
    parts = []

    # ── Outer shell (solid block, will hollow out) ──────────────
    shell = add_box("shell",
                    OUTER_X, OUTER_Y, FLOOR_T + INNER_Z + LIP_H,
                    ox=-WALL, oy=-WALL, oz=-FLOOR_T)

    # ── Inner void ──────────────────────────────────────────────
    void = add_box("void", INNER_X, INNER_Y, INNER_Z + LIP_H + 0.5)
    boolean_op(shell, void, 'DIFFERENCE')
    parts.append(shell)

    # ── NodeMCU standoffs ────────────────────────────────────────
    for dx in [0, NCU_MH_SL]:
        for dy in [0, NCU_MH_SW]:
            cx = NCU_X0 + ncu_mx + dx
            cy = NCU_Y0 + ncu_my + dy
            post = add_cylinder(f"ncu_post_{dx}_{dy}", POST_OD, POST_H, cx, cy, 0)
            bore = add_cylinder(f"ncu_bore_{dx}_{dy}", POST_ID, POST_H+0.1, cx, cy, 0)
            boolean_op(post, bore, 'DIFFERENCE')
            parts.append(post)

    # ── MPR121 #1 standoffs ──────────────────────────────────────
    mpr_x_offsets = [MPR_L * 0.15, MPR_L * 0.85]
    mpr_cy = MPR1_Y0 + MPR_W/2
    for i, dx in enumerate(mpr_x_offsets):
        cx = MPR1_X0 + dx
        post = add_cylinder(f"mpr1_post_{i}", POST_OD, POST_H, cx, mpr_cy, 0)
        bore = add_cylinder(f"mpr1_bore_{i}", POST_ID, POST_H+0.1, cx, mpr_cy, 0)
        boolean_op(post, bore, 'DIFFERENCE')
        parts.append(post)

    # ── MPR121 #2 standoffs ──────────────────────────────────────
    mpr2_cy = MPR2_Y0 + MPR_W/2
    for i, dx in enumerate(mpr_x_offsets):
        cx = MPR2_X0 + dx
        post = add_cylinder(f"mpr2_post_{i}", POST_OD, POST_H, cx, mpr2_cy, 0)
        bore = add_cylinder(f"mpr2_bore_{i}", POST_ID, POST_H+0.1, cx, mpr2_cy, 0)
        boolean_op(post, bore, 'DIFFERENCE')
        parts.append(post)

    # ── Join all base geometry ────────────────────────────────────
    base_obj = join_objects(parts, "BASE")

    # ── Micro-USB cutout ─────────────────────────────────────────
    usb_cy = NCU_Y0 + NCU_W/2
    usb_cz = POST_H + NCU_PCB_T + 2.0   # approx centre of USB port
    usb_cut = add_box("usb_cut",
                      WALL+1, USB_W+1.5, USB_H+1.5,
                      ox=-WALL-0.1,
                      oy=usb_cy - (USB_W+1.5)/2,
                      oz=usb_cz - (USB_H+1.5)/2)
    boolean_op(base_obj, usb_cut, 'DIFFERENCE')

    # ── Sensor wire egress holes on +Y wall ──────────────────────
    for i in range(3):
        wx = INNER_X * (i + 0.5) / 3
        wz = POST_H + MPR_H/2
        hole = add_cylinder(f"wire_y_{i}", WIRE_D, WALL+0.5,
                            wx, INNER_Y - 0.1, wz)
        # rotate 90° around X so cylinder axis is along Y
        hole.rotation_euler[0] = 1.5708
        bpy.ops.object.transform_apply(rotation=True)
        boolean_op(base_obj, hole, 'DIFFERENCE')

    # ── I²C wire egress holes on +X wall ─────────────────────────
    for j in range(2):
        wz = POST_H + 4 + j * 6.5
        hole = add_cylinder(f"wire_x_{j}", WIRE_D, WALL+0.5,
                            INNER_X - 0.1, INNER_Y/2, wz)
        hole.rotation_euler[1] = 1.5708
        bpy.ops.object.transform_apply(rotation=True)
        boolean_op(base_obj, hole, 'DIFFERENCE')

    set_color(base_obj, 0.22, 0.48, 0.72, 1.0)   # steel blue
    return base_obj


# ────────────────────────────────────────────────────────────────
#  BUILD LID
# ────────────────────────────────────────────────────────────────

def build_lid():
    # Offset lid above base so both are visible together
    lift = FLOOR_T + INNER_Z + 12

    # ── flat top panel ───────────────────────────────────────────
    panel = add_box("lid_panel",
                    OUTER_X, OUTER_Y, LID_T,
                    ox=-WALL, oy=-WALL, oz=lift)

    # ── inner retaining lip ──────────────────────────────────────
    c = LIP_CLR
    lip_outer = add_box("lip_outer",
                        INNER_X + 2*c, INNER_Y + 2*c, LIP_H,
                        ox=-c, oy=-c, oz=lift - LIP_H)
    lip_void  = add_box("lip_void",
                        INNER_X + 2*c - 2*LIP_W,
                        INNER_Y + 2*c - 2*LIP_W,
                        LIP_H + 0.5,
                        ox=-c + LIP_W, oy=-c + LIP_W, oz=lift - LIP_H - 0.1)
    boolean_op(lip_outer, lip_void, 'DIFFERENCE')

    lid_obj = join_objects([panel, lip_outer], "LID")

    # ── antenna slot ─────────────────────────────────────────────
    ant_slot = add_box("ant_slot",
                       13, 4, LID_T + 0.5,
                       ox=INNER_X - 13 - WALL,
                       oy=-WALL + 3,
                       oz=lift - 0.1)
    boolean_op(lid_obj, ant_slot, 'DIFFERENCE')

    # ── ventilation slots ─────────────────────────────────────────
    for i in range(4):
        slot = add_box(f"vent_{i}",
                       3, NCU_W - 4, LID_T + 0.5,
                       ox=8 + i*7 - WALL,
                       oy=-WALL + 2,
                       oz=lift - 0.1)
        boolean_op(lid_obj, slot, 'DIFFERENCE')

    set_color(lid_obj, 0.22, 0.72, 0.48, 0.75)   # translucent green tint
    return lid_obj


# ────────────────────────────────────────────────────────────────
#  GHOST BOARD VISUALISATIONS (for reference, hidden by default)
# ────────────────────────────────────────────────────────────────

def add_board_visualization():
    """Add transparent board shapes so you can see fit inside the case."""
    boards = []

    # NodeMCU
    ncu = add_box("VIZ_NodeMCU", NCU_L, NCU_W, NCU_H,
                  NCU_X0, NCU_Y0, POST_H)
    set_color(ncu, 0.1, 0.6, 0.2, 0.4)
    ncu.hide_viewport = True
    boards.append(ncu)

    # MPR121 #1
    m1 = add_box("VIZ_MPR121_1", MPR_L, MPR_W, MPR_H,
                 MPR1_X0, MPR1_Y0, POST_H)
    set_color(m1, 0.8, 0.5, 0.1, 0.4)
    m1.hide_viewport = True
    boards.append(m1)

    # MPR121 #2
    m2 = add_box("VIZ_MPR121_2", MPR_L, MPR_W, MPR_H,
                 MPR2_X0, MPR2_Y0, POST_H)
    set_color(m2, 0.8, 0.5, 0.1, 0.4)
    m2.hide_viewport = True
    boards.append(m2)
    return boards


# ────────────────────────────────────────────────────────────────
#  MAIN
# ────────────────────────────────────────────────────────────────

def main():
    new_scene()
    print("Building base...")
    base = build_base()
    print("Building lid...")
    lid  = build_lid()
    print("Adding board visualizations (hidden by default)...")
    add_board_visualization()

    # ── Camera & light for a nice preview ───────────────────────
    bpy.ops.object.camera_add(location=(mm(150), mm(-120), mm(100)))
    cam = bpy.context.active_object
    cam.rotation_euler = (1.1, 0, 0.8)
    bpy.context.scene.camera = cam

    bpy.ops.object.light_add(type='SUN', location=(mm(100), mm(-100), mm(200)))
    sun = bpy.context.active_object
    sun.data.energy = 3

    # ── Auto-export STL files next to the .blend ─────────────────
    blend_path = bpy.data.filepath
    if blend_path:
        out_dir = os.path.dirname(blend_path)
        for part_name, obj in [("base", base), ("lid", lid)]:
            stl_path = os.path.join(out_dir, f"nodemcu_mpr121_{part_name}.stl")
            bpy.ops.object.select_all(action='DESELECT')
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            bpy.ops.export_mesh.stl(
                filepath=stl_path,
                use_selection=True,
                global_scale=1000   # convert back from metres to mm for STL
            )
            print(f"Exported: {stl_path}")
    else:
        print("Save the .blend file first to enable auto STL export.")

    print(f"\n✅ Done!  Outer: {OUTER_X:.0f} × {OUTER_Y:.0f} × {FLOOR_T+INNER_Z+LID_T:.0f} mm")
    print("   VIZ_NodeMCU, VIZ_MPR121_1/2 objects are hidden — unhide to check board fit.")


main()
