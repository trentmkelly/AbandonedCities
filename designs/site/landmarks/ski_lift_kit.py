"""The chair of the lift, which hangs at the station and at every mast. Saves nothing."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalet_kit import *

STEEL, DARK = "light_gray_concrete", "polished_deepslate"


def rope(d, x, y, z1, z2):
    d.box(x, y, z1, x, y, z2, "iron_chain[axis=z]")


def chair(d, x, y, z, facing, out, hang=3):
    """A bench for two under the rope at x, y, z. People look towards `facing`; the second seat is on the side `out`, -1 for west."""
    for up in range(1, hang + 1):
        d.set(x, y - up, z, "iron_chain[axis=y]")
    low = y - hang - 2
    for i in (0, out):
        d.set(x + i, low + 1, z, panel(facing, "mangrove"))
        d.set(x + i, low, z, stairs("mangrove", opposite(facing)))
