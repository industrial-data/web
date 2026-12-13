"""Control only the dedicated local Blender session started by connect.py."""

import asyncio
import os
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent


async def main():
    env = dict(os.environ, BLENDER_HOST="127.0.0.1", DISABLE_TELEMETRY="true")
    env.setdefault("BLENDER_PORT", "19876")
    server = StdioServerParameters(
        command=str(Path(sys.executable).with_name("mcp-for-blender")), env=env
    )
    async with stdio_client(server) as streams, ClientSession(*streams) as client:
        await client.initialize()

        async def run(name, **args):
            response = await client.call_tool(name, arguments=args)
            result = response.content[0].text
            print(result)
            if response.isError or (
                name == "execute_blender_code" and "executed successfully" not in result
            ):
                raise RuntimeError(result)

        await run("get_scene_info")
        guard = f"import bpy, runpy\nassert bpy.app.driver_namespace.get('film_folder') == {str(ROOT)!r}\n"
        action = sys.argv[1] if len(sys.argv) > 1 else "check"
        if action == "build":
            await run(
                "execute_blender_code",
                code=guard + f"runpy.run_path({str(ROOT / 'film.py')!r},run_name='__main__')",
            )
            await run("get_scene_info")
        elif action == "stop":
            await run(
                "execute_blender_code",
                code=guard
                + "bpy.app.timers.register(lambda: (bpy.ops.blendermcp.stop_server(), None)[1], first_interval=2)",
            )
        else:
            await run(
                "execute_blender_code",
                code=guard
                + "print(bpy.app.version_string, bpy.context.scene.name, len(bpy.data.objects))",
            )


if __name__ == "__main__":
    asyncio.run(main())
