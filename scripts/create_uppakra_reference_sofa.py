"""Build a three-seat sofa inspired by the supplied low red fabric reference."""

import math
from pathlib import Path

import bpy
from mathutils import Vector


OUTPUT_DIR = Path(r"D:\MjtProject\Mjt_Github\blender_mcp_test\output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.materials,
        bpy.data.cameras,
        bpy.data.lights,
    ):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)
    for collection in list(bpy.data.collections):
        bpy.data.collections.remove(collection)


def make_material(name, color, roughness=0.7, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def rounded_box(name, location, dimensions, mat, bevel=0.045, segments=5,
                rotation=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler = rotation

    modifier = obj.modifiers.new("Upholstery softness", "BEVEL")
    modifier.width = bevel
    modifier.segments = segments
    modifier.limit_method = "ANGLE"
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def seam_loop(name, points, mat, radius=0.007):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, coordinate in zip(spline.points, points):
        point.co = (*coordinate, 1.0)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_seat_seam(name, center_x, y, z, half_x, half_y, mat):
    return seam_loop(
        name,
        [
            (center_x - half_x, y - half_y, z),
            (center_x + half_x, y - half_y, z),
            (center_x + half_x, y + half_y, z),
            (center_x - half_x, y + half_y, z),
            (center_x - half_x, y - half_y, z),
        ],
        mat,
    )


def add_back_seam(name, center_x, y, center_z, half_x, half_z, angle, mat):
    # Seam follows a cushion in its local X/Z plane and shares its backward tilt.
    obj = seam_loop(
        name,
        [
            (-half_x, 0, -half_z),
            (half_x, 0, -half_z),
            (half_x, 0, half_z),
            (-half_x, 0, half_z),
            (-half_x, 0, -half_z),
        ],
        mat,
    )
    obj.location = (center_x, y, center_z)
    obj.rotation_euler.x = angle
    return obj


def make_leg(name, location, front=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.025, depth=0.17, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler.x = math.radians(2 if front else -2)
    obj.data.materials.append(metal)
    bevel = obj.modifiers.new("Leg edge", "BEVEL")
    bevel.width = 0.005
    bevel.segments = 2
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


clear_scene()
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "METERS"

sofa_collection = bpy.data.collections.new("Reference Red Three Seat Sofa")
scene.collection.children.link(sofa_collection)

# Muted brick-red textile with darker stitching, matching the supplied image.
fabric = make_material("Brick Red Fabric", (0.095, 0.009, 0.006), roughness=0.88)
fabric_light = make_material("Brick Red Cushion", (0.145, 0.017, 0.011), roughness=0.9)
seam = make_material("Dark Red Seams", (0.042, 0.003, 0.002), roughness=0.92)
metal = make_material("Black Metal Legs", (0.012, 0.014, 0.014), roughness=0.34, metallic=0.82)
floor_mat = make_material("White Studio", (0.86, 0.855, 0.84), roughness=0.76)

# Low, long frame. Overall visual size is approximately 2.30 x 0.91 x 0.83 m.
rounded_box("Lower_Base", (0, 0.03, 0.285), (2.10, 0.78, 0.20), fabric, 0.035, 4)
rounded_box("Front_Apron", (0, -0.395, 0.295), (2.08, 0.105, 0.20), fabric, 0.025, 3)
rounded_box("Back_Frame", (0, 0.355, 0.56), (2.02, 0.14, 0.46), fabric, 0.04, 4,
            rotation=(math.radians(-5), 0, 0))

# Narrow, straight-edged arms with softly padded caps.
rounded_box("Left_Arm", (-1.105, 0.015, 0.505), (0.20, 0.84, 0.49), fabric, 0.04, 4)
rounded_box("Right_Arm", (1.105, 0.015, 0.505), (0.20, 0.84, 0.49), fabric, 0.04, 4)
rounded_box("Left_Arm_Cap", (-1.105, -0.015, 0.755), (0.22, 0.82, 0.085), fabric_light, 0.035, 4)
rounded_box("Right_Arm_Cap", (1.105, -0.015, 0.755), (0.22, 0.82, 0.085), fabric_light, 0.035, 4)

# The reference uses two broad seat cushions for a three-person sofa.
for index, x in enumerate((-0.505, 0.505), 1):
    rounded_box(
        f"Wide_Seat_Cushion_{index}", (x, -0.105, 0.49), (0.96, 0.64, 0.165),
        fabric_light, 0.055, 5,
    )
    add_seat_seam(
        f"Seat_Seam_{index}", x, -0.105, 0.573, 0.455, 0.295, seam
    )

# Two large loose back cushions, lightly reclined and separated at center.
back_angle = math.radians(-6)
for index, x in enumerate((-0.505, 0.505), 1):
    rounded_box(
        f"Large_Back_Cushion_{index}", (x, 0.19, 0.72), (0.96, 0.18, 0.43),
        fabric_light, 0.065, 6, rotation=(back_angle, 0, 0),
    )
    add_back_seam(
        f"Back_Seam_{index}", x, 0.093, 0.72, 0.445, 0.19,
        back_angle, seam,
    )

# Characteristic small side pillows leaning inward against both arms.
rounded_box(
    "Left_Side_Pillow", (-0.89, 0.03, 0.70), (0.31, 0.15, 0.32),
    fabric_light, 0.065, 6,
    rotation=(math.radians(-8), math.radians(-18), math.radians(-8)),
)
rounded_box(
    "Right_Side_Pillow", (0.89, 0.03, 0.70), (0.31, 0.15, 0.32),
    fabric_light, 0.065, 6,
    rotation=(math.radians(-8), math.radians(18), math.radians(8)),
)

# Four slim black legs plus the subtle center support visible in the reference.
for x, side in ((-0.94, "L"), (0.94, "R")):
    make_leg(f"Front_Leg_{side}", (x, -0.31, 0.085), True)
    make_leg(f"Rear_Leg_{side}", (x, 0.29, 0.085), False)
make_leg("Center_Front_Support", (0, -0.315, 0.085), True)

# Move all sofa geometry and seams into the export collection.
for obj in list(scene.objects):
    if obj.type not in {"MESH", "CURVE"}:
        continue
    for source in list(obj.users_collection):
        source.objects.unlink(obj)
    sofa_collection.objects.link(obj)

# Minimal white studio matching the catalog-style reference.
rounded_box("Studio_Floor", (0, 0, -0.035), (7.0, 7.0, 0.07), floor_mat, 0.01, 2)

bpy.ops.object.camera_add(location=(3.2, -6.0, 1.72))
camera = bpy.context.object
camera.name = "Reference_Camera"
camera.data.lens = 68
point_at(camera, (0, 0.0, 0.44))
scene.camera = camera


def area_light(name, location, energy, size, color):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    light.data.shape = "DISK"
    light.data.size = size
    light.data.color = color
    point_at(light, (0, 0, 0.45))


area_light("Large_Key", (-3.0, -3.2, 4.2), 1050, 3.2, (1.0, 0.92, 0.86))
area_light("Soft_Fill", (3.3, -1.6, 2.8), 600, 2.8, (0.86, 0.91, 1.0))
area_light("Top_Rim", (0.0, 2.5, 3.7), 720, 2.4, (1.0, 0.88, 0.80))

scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1000
scene.render.resolution_y = 750
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(OUTPUT_DIR / "uppakra_reference_sofa_preview.png")
scene.world.use_nodes = True
world_background = scene.world.node_tree.nodes.get("Background")
world_background.inputs["Color"].default_value = (0.88, 0.88, 0.88, 1.0)
world_background.inputs["Strength"].default_value = 0.45

bpy.ops.object.select_all(action="DESELECT")
for obj in sofa_collection.objects:
    obj.select_set(True)

bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT_DIR / "uppakra_reference_sofa.blend"))
bpy.ops.export_scene.gltf(
    filepath=str(OUTPUT_DIR / "uppakra_reference_sofa.glb"),
    export_format="GLB",
    use_selection=True,
)
bpy.ops.wm.obj_export(
    filepath=str(OUTPUT_DIR / "uppakra_reference_sofa.obj"),
    export_selected_objects=True,
    export_materials=True,
)
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT_DIR / "uppakra_reference_sofa.blend"))

print("REFERENCE_SOFA_BUILD_COMPLETE")
print(f"Objects: {len(sofa_collection.objects)}")
print(f"Blend: {OUTPUT_DIR / 'uppakra_reference_sofa.blend'}")
print(f"GLB: {OUTPUT_DIR / 'uppakra_reference_sofa.glb'}")
print(f"OBJ: {OUTPUT_DIR / 'uppakra_reference_sofa.obj'}")
print(f"Preview: {OUTPUT_DIR / 'uppakra_reference_sofa_preview.png'}")
