"""Validate the reference-based sofa scene through Blender MCP."""

import bpy
from mathutils import Vector


collection = bpy.data.collections.get("Reference Red Three Seat Sofa")
assert collection is not None, "Missing reference sofa collection"
objects = [obj for obj in collection.objects if obj.type in {"MESH", "CURVE"}]
assert len(objects) == 22, len(objects)
assert all(bpy.data.objects.get(f"Wide_Seat_Cushion_{i}") for i in (1, 2)), "Missing seat cushion"
assert all(bpy.data.objects.get(f"Large_Back_Cushion_{i}") for i in (1, 2)), "Missing back cushion"
assert bpy.data.objects.get("Left_Side_Pillow"), "Missing left pillow"
assert bpy.data.objects.get("Right_Side_Pillow"), "Missing right pillow"

corners = [obj.matrix_world @ Vector(corner) for obj in objects for corner in obj.bound_box]
minimum = Vector(tuple(min(v[i] for v in corners) for i in range(3)))
maximum = Vector(tuple(max(v[i] for v in corners) for i in range(3)))
dimensions = maximum - minimum

print(f"Measured bounds: {dimensions.x:.3f} x {dimensions.y:.3f} x {dimensions.z:.3f} m")
assert 2.2 <= dimensions.x <= 2.5, f"Width {dimensions.x:.3f} outside expected range"
assert 0.8 <= dimensions.y <= 1.0, f"Depth {dimensions.y:.3f} outside expected range"
assert 0.70 <= dimensions.z <= 1.00, f"Height {dimensions.z:.3f} outside expected range"

print("REFERENCE_SOFA_VALIDATION_OK")
print(f"Objects: {len(objects)}")
print(f"Bounds: {dimensions.x:.3f} x {dimensions.y:.3f} x {dimensions.z:.3f} m")
