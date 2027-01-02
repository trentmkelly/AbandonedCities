"""A tall mast of the ropeway: one climbs beside a foot, then up the middle, then up the thin neck to the saddles and out onto the arms."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cable_mast_kit import *
from kit import Design

d = Design("cable_mast", "Ropeway mast", size=15, world="site")
mast(d, 40, (11, 29), [11, 20, 29])
d.loot(5, 30, 9, "tools", "east")
d.set(9, 30, 9, "barrel[facing=up]")                                 # A lunch, as high as it gets
d.set(9, 31, 9, "flower_pot")
d.set(4, 12, 4, "barrel[facing=up]")
d.save()
