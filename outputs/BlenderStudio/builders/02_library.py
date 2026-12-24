"""Yūgyōji. Build with studio.py build builders/02_library.py. Components are local modules."""
import bpy,sys
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,str(Path(__file__).resolve().parent/'kami'))
from geo import *
import stage,surface,shell,archive
stage.configure()
surface.palette()
slide=shell.shell(True)
import sun,hall
sun.world()
hall.construct()
import alcove
alcove.construct()
import atrium
atrium.construct()
import estate,island
estate.construct()
island.construct()
import garden
garden.plants()
import gallery
gallery.construct()
import salon
salon.construct(slide)
import sanctum
sanctum.construct()
archive.catalog.finish()
stage.rig()
stage.finish()
bpy.ops.file.pack_all()
stage.save("Yugyouji_MagicLibrary_Master.blend",frame=616)
