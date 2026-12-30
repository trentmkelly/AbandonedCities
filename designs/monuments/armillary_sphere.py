import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import Design, stairs, slab, log
from sculpt import *

# The rings of the heavens around a small earth, twelve blocks across, above a floor of stars
S = 15
C = 7
M = 7.5
d = Design("armillary_sphere", "The Heavens", type="plaza", size=S, monument=True)
GREEN, BROWN, GOLD = "waxed_oxidized_cut_copper", "waxed_weathered_cut_copper", "waxed_cut_copper"
SEA, LAND = "cyan_concrete", "smooth_sandstone"

# The floor: night, with a ring of light paving around it. The stars are the same every time
STARS = {(1, 3), (2, 5), (1, 9), (2, 11), (3, 12), (3, 2), (5, 1), (4, 3), (9, 1), (11, 2), (12, 4), (13, 6), (13, 9), (12, 10), (11, 12), (9, 13), (5, 13), (1, 6), (12, 12)}
for x in range(S):
    for z in range(S):
        r = math.hypot(x - C, z - C)
        d.set(x, 0, z, "smooth_quartz" if (x, z) in STARS else "road" if r < 7.4 else "paving")

# Four round steps up to the drum that holds the rings
for y, r in ((1, 5.3), (2, 4.3), (3, 3.3), (4, 2.3)):
    for x in range(S):
        for z in range(S):
            dx, dz = x - C, z - C
            far = math.hypot(dx, dz)
            if far <= r:
                side = ("west" if dx > 0 else "east") if abs(dx) > abs(dz) else ("north" if dz > 0 else "south")
                d.set(x, y, z, stairs("trim", side) if far > r - 1 and y < 4 else "trim")
for z, side in ((C - 1, "south"), (C + 1, "north")):
    d.box(C - 1, 5, z, C + 1, 5, z, stairs("trim", side))

H = 12.5
middle = np.array((M, H, M))
tilt = math.radians(35)
pole = np.array((math.sin(tilt), math.cos(tilt), 0))
across = np.array((math.cos(tilt), -math.sin(tilt), 0))
side = np.array((0, 0, 1))
lean = math.radians(28)
sun = frame(pole * math.cos(lean) + side * math.sin(lean), (1, 0, 0))

meridian = ring(middle, 7.0, .5, ((1, 0, 0), (0, 0, 1), (0, 1, 0)))
equator = ring(middle, 5.6, .5, (across, pole, side), wide=.55)
turn = math.radians(50)
colure = ring(middle, 5.6, .5, (pole, across * math.cos(turn) + side * math.sin(turn), side * math.cos(turn) - across * math.sin(turn)), wide=.5)
ecliptic = ring(middle, 4.5, .5, (sun[1], sun[0], sun[2]), wide=.6)
arrow = union(limb(middle - pole * 8.2, middle + pole * 8, .62),
              limb(middle + pole * 7.4, middle + pole * 9.2, 1.3, .3),
              block(middle - pole * 7.8, (1.0, .8, .45), (across, pole, side)))
earth = ball(middle, 2.4)
land = both(earth, union(ball(middle + (-1.2, .9, 1.4), 1.3), ball(middle + (1.2, -.6, 1.3), 1.2), ball(middle + (.9, 1.0, -1.5), 1.4), ball(middle + (-1.3, -1.3, -1.0), 1.2)))
carve(d, [(meridian, GREEN), (equator, GREEN), (arrow, GOLD), (ecliptic, GOLD), (earth, SEA), (land, LAND)], 5, 24, keep=True)
d.save()
