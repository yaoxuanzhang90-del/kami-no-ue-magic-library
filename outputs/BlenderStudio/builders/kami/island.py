from shell import *
from furniture import *
def ground():
    g=Geo()
    g.lathe((-11,9.413,-2.184),[(42.3,-5.41),(41.36,-1.25),(40.26,.111),(39.31,.94),(38.7,1.194)],'lawn',120)
    g.cyl((-11,9,-3.725),221,.242,'ocean',160)
    g.b((0,-20.68,-1.113),(3.26,34.1,.289),'path',.011)
    for s in (-1,1):
        for j in range(40):
            g.b((s*1.644,-4.471-j*.714,-1.011),(.153,.703,.129),'ashlar3',.015)
    for s in (-1,1):
        g.b((s*8.112,-5.089,-1.106),(12.912,1.600,.292),'path',.006)
    g.finish('Island / Flagstone approach',EX)
def construct():
    ground()
    mist((0,-16.546,10),(49.7,32.69,23.52),'islandAir')
    light('Day / sky fill',(-6.435,-10.74,9.111),856,rgb('cddcfd'),8.69,target=(-1.176,-.12,2.445))
