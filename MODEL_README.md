# Reference Three-Seat Sofa

This repository includes a Blender model created through the Blender MCP bridge,
based on a supplied product reference image.

## Final reference model

- `output/uppakra_reference_sofa.blend` - editable Blender project
- `output/uppakra_reference_sofa.glb` - glTF binary export
- `output/uppakra_reference_sofa.obj` and `.mtl` - OBJ export
- `output/uppakra_reference_sofa_preview.png` - rendered preview
- `scripts/create_uppakra_reference_sofa.py` - reproducible Blender build script
- `scripts/verify_uppakra_reference_sofa.py` - scene validation script

The validated model contains 22 geometry objects and has approximate bounds of
2.430 x 0.892 x 0.944 meters.

## Blender MCP helpers

- `scripts/bootstrap_blender_mcp.py` loads the existing add-on for a Blender session.
- `scripts/send_blender_mcp_command.py` sends a Blender Python script through the
  add-on's local MCP socket bridge.

