import sys,bpy
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,str(Path(__file__).resolve().parent/'kami'))
import stage
stage.configure()
stage.grey()
stage.save("Yugyouji_Layout.blend")
