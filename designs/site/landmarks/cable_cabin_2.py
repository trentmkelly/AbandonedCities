"""The other cabin, the older one: yellow and cream, its doors wide open high above nothing, with only a pair of skis inside."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cable_kit import *
from kit import Design

d = Design("cable_cabin_2", "Cable car", type="cable_cabin", size=9, world="site")
cabin(d, 4, 0, 4, body="yellow_concrete", hatch=True, door=True, gate="west", wood="bamboo")
for z in (1, 7):
    for x in (3, 4, 5):
        d.set(x, 1, z, stairs("bamboo", "north" if z == 1 else "south"))
for z in (5, 6):                                                    # Side benches
    d.set(5, 1, z, stairs("bamboo", "east"))
d.set(5, 1, 2, stairs("bamboo", "east"))
# The skis lean in the corner, tips up
for z in (5, 6):
    d.set(3, 1, z, flap("cherry", "east"))
    d.set(3, 2, z, flap("cherry", "east"))
d.arrival(4, 1, 3)
d.mark(4, 10, 4, "cable")
d.save()
