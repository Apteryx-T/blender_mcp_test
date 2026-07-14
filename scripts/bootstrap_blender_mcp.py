"""Load the existing Blender MCP add-on for the current Blender session."""

import importlib.util
from pathlib import Path


project_dir = Path(__file__).resolve().parents[1]
addon_path = project_dir / "addon.py"

spec = importlib.util.spec_from_file_location("blender_mcp", addon_path)
addon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(addon)
addon.register()

print("BLENDER_MCP_READY")

