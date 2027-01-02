"""Two tarred poles under one beam, for the thin lines that branch off to farms and pumps. Somebody keeps bees up there."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grid_kit import *
from kit import Design

d = Design("pole_line", "Wooden poles", size=7, world="site")
C = 3
poles(d, C, C, (0, 1))
for y in range(1, 14):                                            # Rungs, and a board to sit on
    d.set(C + 2, y, C - 1, "ladder[facing=north]")
for x in range(C - 1, C + 2):
    d.set(x, 12, C - 1, "wood_trapdoor[facing=south,half=top,open=false]")
d.set(C - 1, 13, C - 1, "beehive[facing=north]")
d.save()
