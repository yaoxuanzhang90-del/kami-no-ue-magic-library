"""Spatial revision of the one-take library.

Keeps the validated architecture and materials while revising the opening
camera score to begin above the real 3-D garden and approach the estate
entrance slowly. The source master is never overwritten.
"""
import bpy, sys
from pathlib import Path

bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, str(Path(__file__).resolve().parent / 'kami'))
from geo import *
import stage, surface, shell, archive

stage.configure()
surface.palette()
slide = shell.shell(True)
import sun, hall
sun.world()
hall.construct()
import alcove
alcove.construct()
import atrium
atrium.construct()
import estate, island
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

# Use the existing validated score from the rotunda onward. The first 15 s
# are replaced with an elevated garden survey and a measured descent to the
# portico. Positive pitch looks upward in the rig, so the aerial values are
# negative and level out as the camera reaches the entrance.
import path85
path85.SCORE = [
    (0.0,   0.00, -30.00, 18.00,   0.0, -24.0, 30.0, 36.0, 5.6),
    (3.5,   0.00, -28.00, 16.00,   0.0, -20.5, 30.0, 34.0, 5.4),
    (7.0,  -0.20, -24.00, 12.00,   0.5, -15.5, 29.0, 29.0, 5.0),
    (10.5, -0.30, -18.00,  7.50,   1.0,  -9.5, 27.0, 22.0, 4.6),
    (13.0, -0.20, -10.00,  4.50,   1.0,  -4.0, 25.0, 14.0, 4.3),
    *path85.SCORE[6:],
]
path85.MARKS = [
    (1, 'I   •   Garden approach'),
    (313, 'II   •   The Rotunda'),
    (577, 'III   •   The Rose'),
    (937, 'IV   •   Yoruko'),
    (1225, 'V   •   The Gallery'),
    (1405, 'VI   •   Tea at home'),
    (1561, 'VII   •   Grimoire Vault'),
    (1873, 'Coda   •   The Page'),
]
path85.times = [p[0] for p in path85.SCORE]
path85.raw_pose.cache_clear()
path85.pose_at.cache_clear()
path85.rig()
stage.finish()
bpy.ops.file.pack_all()
stage.save('Yugyouji_MagicLibrary_Master_SpatialRevision.blend', frame=616)
