"""A low mast of the ropeway, for the crests."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cable_mast_kit import *
from kit import Design

d = Design("cable_mast_low", "Ropeway mast", type="cable_mast", size=15, world="site")
mast(d, 20, (4, 9), [4, 9])
d.set(9, 10, 9, "barrel[facing=up]")
d.set(5, 10, 5, "cauldron")
d.save()
