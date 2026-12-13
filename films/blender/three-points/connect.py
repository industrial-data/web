"""Run in a fresh Blender window only. Install nothing into the user's preferences."""

import bpy
import os
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "work/mcp"))
import addon

addon.register()
bpy.context.scene.blendermcp_port = int(os.environ.get("BLENDER_PORT", "19876"))
bpy.context.scene.blendermcp_auto_start_server = False
bpy.ops.blendermcp.start_server()
bpy.context.scene.name = "East Quay | Blender production"
bpy.app.driver_namespace["film_folder"] = str(root)
print("Local film session", bpy.context.scene.blendermcp_server_running, flush=True)
