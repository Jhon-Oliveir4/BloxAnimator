import sys
import bpy

MOD = "bl_ext.user_default.roblox_animations_importer_exporter"


def _ligar():
    srv = sys.modules[MOD + ".server.server"]
    ok = srv.start_server(31337)
    print("SERVIDOR_31337", ok)
    return None


bpy.app.timers.register(_ligar, first_interval=1.0)
