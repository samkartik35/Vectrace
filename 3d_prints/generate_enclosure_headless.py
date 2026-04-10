"""
NodeMCU v3 + 2x MPR121 Enclosure — Blender headless generator (v3)
Robust approach: build all geometry without join(), apply booleans correctly.
Run: blender -b --python generate_enclosure_headless.py
"""

import bpy, bmesh, struct, os, math

OUT_DIR = r"c:\Users\samka\OneDrive\Desktop\DAIDP\3d_prints"

# ── Parameters (mm) ──────────────────────────────────────────────
NCU_L, NCU_W, NCU_H  = 58.0, 31.0, 13.0
NCU_PCB_T             =  1.6
NCU_MH_SL, NCU_MH_SW = 45.0, 22.5
USB_W, USB_H          =  9.0,  4.0

MPR_L, MPR_W, MPR_H  = 33.0, 19.0,  7.0

WALL   = 2.0;  FLOOR_T = 1.5;  LID_T  = 1.8
GAP    = 0.5;  SEP     = 4.0
POST_H = 3.0;  POST_OD = 5.0;  POST_ID = 3.4
WIRE_D = 6.0;  LIP_H   = 2.5;  LIP_W  = 1.2;  LIP_CLR = 0.15

NCU_ZONE_W = NCU_W + 2*GAP
MPR_PAIR_X = 2*MPR_L + 3*GAP
MPR_ZONE_W = MPR_W  + 2*GAP
INNER_X    = max(NCU_L + 2*GAP, MPR_PAIR_X)
INNER_Y    = NCU_ZONE_W + SEP + MPR_ZONE_W
INNER_Z    = max(NCU_H, MPR_H) + POST_H
OUTER_X    = INNER_X + 2*WALL
OUTER_Y    = INNER_Y + 2*WALL
MPR_Y0     = NCU_ZONE_W + SEP
NCU_X0, NCU_Y0   = GAP, GAP
MPR1_X0, MPR1_Y0 = GAP, MPR_Y0+GAP
MPR2_X0, MPR2_Y0 = GAP+MPR_L+GAP, MPR_Y0+GAP
ncu_mx = (NCU_L - NCU_MH_SL)/2
ncu_my = (NCU_W - NCU_MH_SW)/2
S = 0.001  # mm → metres

print(f"[enclosure] Outer: {OUTER_X:.1f} × {OUTER_Y:.1f} × {FLOOR_T+INNER_Z+LID_T:.1f} mm")

# ── Scene setup ──────────────────────────────────────────────────
def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

# ── Low-level mesh helpers (bmesh, no ops) ───────────────────────
def new_box_obj(name, w, d, h, ox=0, oy=0, oz=0, coll=None):
    """Create a box object directly via bmesh — fully linked to scene."""
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.collection).objects.link(ob)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    # scale & translate verts
    for v in bm.verts:
        v.co.x = v.co.x * w + ox + w/2
        v.co.y = v.co.y * d + oy + d/2
        v.co.z = v.co.z * h + oz + h/2
    bm.to_mesh(me)
    bm.free()
    return ob

def new_cyl_obj(name, dia, h, cx=0, cy=0, cz=0, axis='Z', segs=32, coll=None):
    """Create a cylinder object via bmesh — fully linked to scene."""
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.collection).objects.link(ob)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm,
        cap_ends=True, cap_tris=False,
        segments=segs, radius1=dia/2, radius2=dia/2, depth=h)
    import mathutils
    if axis == 'X':
        bmesh.ops.rotate(bm, verts=bm.verts,
            cent=(0,0,0),
            matrix=mathutils.Matrix.Rotation(math.pi/2, 3, 'Y'))
        for v in bm.verts:
            v.co.x += cx;  v.co.y += cy;  v.co.z += cz
    elif axis == 'Y':
        bmesh.ops.rotate(bm, verts=bm.verts,
            cent=(0,0,0),
            matrix=mathutils.Matrix.Rotation(math.pi/2, 3, 'X'))
        for v in bm.verts:
            v.co.x += cx;  v.co.y += cy;  v.co.z += cz
    else:  # Z (default, cone already along Z)
        for v in bm.verts:
            v.co.x += cx;  v.co.y += cy;  v.co.z += cz
    bm.to_mesh(me)
    bm.free()
    return ob

def apply_bool(target, cutter, op='DIFFERENCE'):
    """Apply boolean modifier on target using cutter, then remove cutter."""
    mod = target.modifiers.new("B","BOOLEAN")
    mod.operation = op
    mod.object    = cutter
    mod.solver    = 'FAST'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier="B")
    coll = cutter.users_collection[0]
    coll.objects.unlink(cutter)
    bpy.data.objects.remove(cutter, do_unlink=True)

# ── STL export (pure Python, version-agnostic) ───────────────────
def export_stl(obj, path):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj  = obj.evaluated_get(depsgraph)
    me        = eval_obj.to_mesh()
    me.calc_loop_triangles()
    # copy before free
    tris = []
    for tri in me.loop_triangles:
        n  = (tri.normal.x, tri.normal.y, tri.normal.z)
        vs = [(me.vertices[vi].co.x*1000,
               me.vertices[vi].co.y*1000,
               me.vertices[vi].co.z*1000) for vi in tri.vertices]
        tris.append((n, vs))
    eval_obj.to_mesh_clear()
    with open(path,'wb') as f:
        f.write(b'\x00'*80)
        f.write(struct.pack('<I', len(tris)))
        for (nx,ny,nz), ((ax,ay,az),(bx,by,bz),(cx,cy,cz)) in tris:
            f.write(struct.pack('<fff',nx,ny,nz))
            f.write(struct.pack('<fff',ax,ay,az))
            f.write(struct.pack('<fff',bx,by,bz))
            f.write(struct.pack('<fff',cx,cy,cz))
            f.write(struct.pack('<H',0))
    kb = os.path.getsize(path)//1024
    print(f"[enclosure] {os.path.basename(path)} — {len(tris)} tris / {kb} KB")

# ╔══════════════════════════════════════════════════════════════╗
# ║  BUILD BASE                                                  ║
# ╚══════════════════════════════════════════════════════════════╝
def build_base():
    # 1. Outer solid block
    base = new_box_obj("BASE",
                       OUTER_X, OUTER_Y, FLOOR_T+INNER_Z+LIP_H,
                       -WALL, -WALL, -FLOOR_T)
    # 2. Hollow out interior
    apply_bool(base, new_box_obj("_void", INNER_X, INNER_Y, INNER_Z+LIP_H+0.5))

    # 3. Standoffs: add solid cylinder then subtract bore
    def standoff(cx, cy, tag):
        post = new_cyl_obj(f"_post{tag}", POST_OD, POST_H, cx, cy, 0)
        bore = new_cyl_obj(f"_bore{tag}", POST_ID, POST_H+0.1, cx, cy, 0)
        apply_bool(post, bore)
        apply_bool(base, post, 'UNION')

    for dx in [0, NCU_MH_SL]:
        for dy in [0, NCU_MH_SW]:
            standoff(NCU_X0+ncu_mx+dx, NCU_Y0+ncu_my+dy, f"n{dx}{dy}")

    for fr in [0.15, 0.85]:
        standoff(MPR1_X0+MPR_L*fr, MPR1_Y0+MPR_W/2, f"m1{fr}")
        standoff(MPR2_X0+MPR_L*fr, MPR2_Y0+MPR_W/2, f"m2{fr}")

    # 4. USB cutout
    usb_cz = POST_H + NCU_PCB_T + 2.0
    apply_bool(base, new_box_obj("_usb",
        WALL+1, USB_W+1.5, USB_H+1.5,
        -WALL-0.5, NCU_Y0+NCU_W/2-(USB_W+1.5)/2, usb_cz-(USB_H+1.5)/2))

    # 5. Sensor wire holes: +Y wall, axis along Y
    for i in range(3):
        wx = INNER_X*(i+0.5)/3
        apply_bool(base, new_cyl_obj(f"_wy{i}", WIRE_D, WALL+1,
                                     wx, INNER_Y+0.1, POST_H+MPR_H/2, axis='Y'))

    # 6. I²C wire holes: +X wall, axis along X
    for j in range(2):
        apply_bool(base, new_cyl_obj(f"_wx{j}", WIRE_D, WALL+1,
                                     INNER_X+0.1, INNER_Y/2, POST_H+4+j*6.5, axis='X'))
    return base

# ╔══════════════════════════════════════════════════════════════╗
# ║  BUILD LID                                                   ║
# ╚══════════════════════════════════════════════════════════════╝
def build_lid():
    c = LIP_CLR
    # panel
    lid = new_box_obj("LID", OUTER_X, OUTER_Y, LID_T, -WALL, -WALL, 0)
    # retaining lip (union lip ring, subtract hollow)
    lip_ring = new_box_obj("_lip", INNER_X+2*c, INNER_Y+2*c, LIP_H, -c, -c, -LIP_H)
    lip_void = new_box_obj("_lipv",
                           INNER_X+2*c-2*LIP_W, INNER_Y+2*c-2*LIP_W, LIP_H+0.5,
                           -c+LIP_W, -c+LIP_W, -LIP_H-0.1)
    apply_bool(lip_ring, lip_void)
    apply_bool(lid, lip_ring, 'UNION')
    # antenna slot
    apply_bool(lid, new_box_obj("_ant", 13, 5, LID_T+0.5,
                                INNER_X-13-WALL, -WALL+3, -0.1))
    # vents
    for i in range(4):
        apply_bool(lid, new_box_obj(f"_vent{i}", 3.5, NCU_W-4, LID_T+0.5,
                                    8+i*7.5-WALL, -WALL+2, -0.1))
    return lid

# ── Main ─────────────────────────────────────────────────────────
clear()
os.makedirs(OUT_DIR, exist_ok=True)

print("[enclosure] Building base ...")
base = build_base()

print("[enclosure] Building lid ...")
lid  = build_lid()

export_stl(base, os.path.join(OUT_DIR, "nodemcu_mpr121_base.stl"))
export_stl(lid,  os.path.join(OUT_DIR, "nodemcu_mpr121_lid.stl"))

print(f"\n[enclosure] ✅ STL files ready in {OUT_DIR}")
