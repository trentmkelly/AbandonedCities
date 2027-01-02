"""One of the sheds in the fields. They are all alike, and there is nothing to see. The door was wedged open.

  Shed     the winch of the lift, humming cabinets | Shaft  32 layers of stairs around the lift, six landings | Bottom  a lobby, and the way into the ring
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ring_kit import *
from kit import Design

d = Design("ring_shed", "Shed in the fields", size=15, world="site")
shed(d)
shaft(d)

# The cabinets at the top, still warm in everybody's memory
for z in range(4, 9):
    d.box(11, 1, z, 11, 3, z, [PALE, WHITE, PALE, CYAN, PALE][z - 4])
    d.set(10, 2, z, [lever("wall", "west"), button("wall", "west"), flap("west"), lever("wall", "west"), button("wall", "west")][z - 4])
d.set(11, 1, 10, "barrel[facing=up]"), d.set(11, 2, 10, "flower_pot")
seat(d, 9, 1, 10, "south")
d.set(3, 2, 10, "tripwire_hook[facing=east]")
for z in (4, 7):
    d.set(2, 4, z, LAMP)

# -5: helmets, coats
for z in range(2, 5):
    locker(d, 1, -4, z, "east", z)
    d.set(1, -2, z, ["cyan_carpet", "light_gray_carpet", "cyan_carpet"][z - 2])
# -10: a phone, a bench, the plan of the ring on the wall
d.box(13, -9, 2, 13, -9, 4, stairs("smooth_quartz", "east"))
phone(d, 12, -8, 4, "north")
d.set(12, -8, 5, CYAN)
d.set(4, -8, 1, CYAN)
# -15: first aid and fire
d.box(13, -14, 11, 13, -12, 13, lambda x, y, z: "lime_concrete" if z == 12 or y == -13 else WHITE)
d.set(12, -13, 12, button("wall", "west"))
d.loot(9, -14, 13, "medical", "north"), d.set(11, -14, 13, "red_concrete"), d.set(11, -13, 13, "lever[face=floor,facing=north]")
d.set(10, -14, 13, "cauldron"), d.box(8, -14, 11, 8, -12, 11, PALE)
phone(d, 8, -13, 13, "east")
# -20: the men of the night shift waited here
d.set(2, -19, 12, "smooth_quartz_slab[type=top]"), d.set(3, -19, 12, "smooth_quartz_slab[type=top]")
d.set(2, -18, 12, "flower_pot"), d.set(3, -18, 12, "candle[candles=1,lit=false]")
seat(d, 1, -19, 12, "west"), seat(d, 3, -19, 13, "south"), seat(d, 2, -19, 11, "north")
d.set(1, -19, 13, "bookshelf"), d.set(1, -18, 13, "potted_dead_bush")
d.set(5, -18, 14, "target"), d.set(5, -18, 13, button("wall", "north"))
d.box(6, -19, 13, 6, -18, 13, PALE), d.set(6, -19, 12, "barrel[facing=north]")
# -25: lockers again, a pair of boots
for z in range(2, 5):
    locker(d, 1, -24, z, "east", z + 1)
# -30: pumps
d.box(13, -29, 2, 13, -29, 4, CUT), d.set(13, -28, 3, "grindstone[face=floor,facing=east]")
for z in (2, 4):
    d.box(13, -28, z, 13, -27, z, chain())

# The lobby: lockers, a phone, a bench, a tool chest
for z in (12, 13):
    locker(d, 3, -31, z, "east", z)
d.set(3, -31, 11, PALE), d.set(3, -30, 11, "flower_pot")
phone(d, 11, -30, 13, "west"), d.set(11, -31, 11, stairs("smooth_quartz", "east")), d.set(11, -31, 12, stairs("smooth_quartz", "east"))
d.loot(3, -31, 3, "tools", "east"), d.box(3, -31, 6, 3, -30, 7, "barrel[facing=east]")
# In the cage: a bag, a flask, a helmet
d.set(6, -16, 7, "barrel[facing=up]"), d.set(6, -15, 7, "cyan_carpet"), d.set(7, -16, 5, "light_gray_carpet"), d.set(8, -16, 5, STEEL)
d.loot(6, -16, 6, "office", "east")
d.save()
