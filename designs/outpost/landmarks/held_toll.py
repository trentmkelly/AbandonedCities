"""The toll office: a barred counter under a false front, scales big enough to weigh a person, and a heap of what people
had to leave behind. The way to the chest behind the bars leads round the back, over the roof and down a hatch.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from kit import Design, stairs, slab, log

d = Design("held_toll", "Toll office", type="pillager_hut", size=9, world="outpost")
R = d.random
RED, WHITE = "red_concrete", "white_concrete"


def trap(kind, facing, half="bottom", open=False):
    """An open one stands against the side it does not face."""
    return f"{kind}_trapdoor[facing={facing},half={half},open={str(open).lower()}]"


# ---------------------------------------------------------------- what carries it: three brackets back to the bridge

for x in (1, 4, 7):
    d.box(x, -5, 8, x, -1, 8, log("wood_log"))
    for z, y in ((7, -4), (6, -3), (5, -3), (4, -2), (3, -2)):
        d.set(x, y, z, log("wood_beam", "z"))
    d.box(x, -1, 0, x, -1, 7, log("wood_beam", "z"))
for x in (1, 4, 7):
    d.set(x, -4, 7, stairs("wood", "north")), d.set(x, -5, 7, stairs("wood", "south", top=True))
d.box(0, -1, 2, 8, -1, 2, log("wood_beam", "x"))
d.box(5, -2, 3, 5, -1, 3, "iron_chain[axis=y]")                  # What was too heavy to carry in hangs below
d.set(5, -3, 3, "barrel[facing=up]")
d.set(2, -2, 2, "iron_chain[axis=y]"), d.set(2, -3, 2, "cauldron")

# ---------------------------------------------------------------- floors

d.box(0, 0, 6, 8, 0, 8, "wood")
d.box(3, 0, 6, 5, 0, 8, "floor")
d.box(1, 0, 1, 7, 0, 5, "wood")
for z in range(0, 6):                                            # The way round the back: whatever plank was at hand
    d.set(0, 0, z, ["wood", trap("wood", "east", "top"), slab("wood", top=True), trap("dark_oak", "east", "top"), "wood", slab("dark_oak", top=True)][z])
for x in range(1, 4):
    d.set(x, 0, 0, slab("wood", top=True) if x != 2 else trap("dark_oak", "south", "top"))
for z in (5, 4, 2, 0):
    d.set(0, 1, z, trap("wood" if z % 2 else "dark_oak", "east", open=True))
d.set(0, 1, 6, "wood_fence_gate[facing=north,open=false]")

# ---------------------------------------------------------------- the office

d.walls(1, 1, 1, 7, 4, 5, "wood")
d.box(1, 1, 1, 1, 2, 5, "wall")
d.box(7, 1, 1, 7, 4, 3, "wall")
d.box(3, 1, 1, 6, 2, 1, "accent")
d.box(4, 3, 1, 5, 4, 1, lambda x, y, z: "wall" if y == 3 else None)
for x, z in ((1, 1), (7, 1), (1, 5), (7, 5)):
    d.box(x, 1, z, x, 5, z, log("dark_oak_log"))
d.box(1, 5, 1, 7, 5, 5, "wood")
d.box(2, 2, 5, 6, 3, 5, "iron_bars")                             # The counter
d.box(2, 1, 5, 6, 1, 5, "accent")
d.box(2, 4, 5, 6, 4, 5, log("dark_oak_log", "x"))
d.clear(4, 2, 5, 4, 2, 5)                                        # Pay here
d.box(2, 1, 6, 6, 1, 6, trap("dark_oak", "south", "top"))
d.set(4, 2, 5, "heavy_weighted_pressure_plate")
d.set(2, 1, 6, None)
d.clear(1, 2, 3, 1, 2, 3), d.set(1, 2, 3, "iron_bars")           # Slits
d.clear(7, 2, 3, 7, 2, 3), d.set(7, 2, 3, "iron_bars")
d.clear(4, 2, 1, 4, 2, 1), d.set(4, 2, 1, "iron_bars")

# The hatch and the ladder down
d.clear(6, 5, 2, 6, 5, 2)
d.box(6, 1, 2, 6, 4, 2, "ladder[facing=west]")
d.set(6, 5, 2, trap("wood", "west", open=True))
# Behind the bars
d.loot(2, 1, 2, "treasure", "east")
d.set(2, 1, 3, "iron_block"), d.set(2, 2, 3, "lantern")
d.set(2, 2, 2, None)
d.set(3, 1, 2, "decorated_pot"), d.set(4, 1, 2, "barrel[facing=up]"), d.set(4, 2, 2, None)
d.set(5, 1, 3, stairs("dark_oak", "north"))
d.set(2, 1, 4, "lectern[facing=east]")
for z in (2, 3, 4):                                              # Every key he was ever given
    d.set(2, 3, z, "tripwire_hook[facing=east]")
d.set(6, 3, 4, "wood_shelf[facing=west]"), d.set(6, 1, 4, "chiseled_bookshelf[facing=west]")
d.set(4, 4, 3, "lantern[hanging=true]")
d.life(4, 1, 4, "pillager")

# ---------------------------------------------------------------- the false front

d.box(1, 6, 5, 7, 9, 5, lambda x, y, z: "wood" if (x + y) % 7 else "accent")
d.box(3, 10, 5, 7, 10, 5, "wood")
for x, h in ((0, 8), (8, 7)):
    d.box(x, 5, 5, x, h, 5, "accent" if x else "wood")
SIGN = [".RRR.", "RRRRR", "RWWWR", "RRRRR", ".RRR."]
for row, text in enumerate(SIGN):
    for i, c in enumerate(text):
        if c != ".":
            d.set(2 + i, 10 - row, 6, RED if c == "R" else WHITE)
for x, y in ((1, 10), (2, 10), (3, 11), (6, 11), (7, 11), (7, 12), (0, 9), (8, 8)):
    d.set(x, y, 5, "wood_fence")
for x in (2, 6):                                                 # Props behind it
    d.set(x, 6, 4, stairs("wood", "south")), d.set(x, 7, 4, "wood_fence")

# The awning: thin posts, so that everybody sees the scales
for x in range(0, 9):
    d.set(x, 5, 6, "roof")
    d.set(x, 5, 7, stairs("roof", "north") if x not in (2, 3) else stairs("gray_wool", "north"))
    d.set(x, 4, 8, stairs("roof", "north") if x not in (5, 6) else None)
d.set(5, 4, 8, trap("dark_oak", "south", "top"))                 # Two tiles short
for x in (1, 7):
    d.box(x, 1, 8, x, 3, 8, "dark_oak_fence")
    d.set(x, 4, 7, stairs("dark_oak", "north", top=True))
d.set(0, 1, 7, "wood_fence")
d.box(8, 1, 6, 8, 2, 6, "wood_fence"), d.set(8, 4, 7, "lantern[hanging=true]"), d.set(0, 4, 7, "lantern[hanging=true]")

# The scales
d.set(4, 5, 7, log("dark_oak_log", "z"))
d.set(4, 4, 7, "iron_block")
d.box(2, 4, 7, 3, 4, 7, slab("dark_oak")), d.box(5, 4, 7, 6, 4, 7, slab("dark_oak", top=True))
d.box(2, 2, 7, 2, 3, 7, "iron_chain[axis=y]"), d.set(2, 1, 7, "anvil[facing=west]")
d.set(6, 3, 7, "iron_chain[axis=y]"), d.set(6, 2, 7, trap("iron", "north"))

# ---------------------------------------------------------------- the boom, raised for now

d.box(0, 1, 8, 0, 2, 8, "accent")
for y in range(3, 12):
    d.set(0, y, 8, RED if y // 2 % 2 else WHITE)
d.set(0, 12, 8, "lantern")

# ---------------------------------------------------------------- payments

d.set(8, 1, 8, "decorated_pot"), d.set(7, 1, 7, "barrel[facing=up]"), d.set(7, 2, 7, "decorated_pot")
d.set(7, 1, 6, "dark_oak_log[axis=y]"), d.set(7, 2, 6, "glass"), d.set(7, 3, 6, "bone_block[axis=z]")      # A clock
d.set(8, 1, 7, "barrel[facing=west]"), d.set(8, 2, 7, "copper_grate")
# A bicycle on the outer wall
for z in (1, 4):
    d.set(8, 2, z, stairs("polished_blackstone", "north")), d.set(8, 2, z + 1, stairs("polished_blackstone", "south"))
    d.set(8, 3, z, stairs("polished_blackstone", "north", top=True)), d.set(8, 3, z + 1, stairs("polished_blackstone", "south", top=True))
d.box(8, 3, 3, 8, 4, 3, "bamboo_fence"), d.set(8, 4, 2, "bamboo_fence"), d.set(8, 4, 4, slab("black_wool"))

# ---------------------------------------------------------------- the roof

d.box(2, 1, 0, 2, 5, 0, "ladder[facing=north]")
for x in range(1, 7):
    if x != 2:
        d.set(x, 6, 1, "wood_fence")
for x in (1, 7):
    for z in (2, 3, 4):
        d.set(x, 6, z, "wood_fence")
d.box(7, 5, 1, 7, 7, 1, "wall"), d.set(7, 8, 1, stairs("trim", "west", top=True)), d.set(6, 8, 1, stairs("trim", "east", top=True))
d.set(7, 9, 1, stairs("trim", "west")), d.set(6, 9, 1, "campfire[facing=south,lit=true,signal_fire=false]")   # A stovepipe
d.box(4, 6, 2, 5, 6, 2, "barrel[facing=up]"), d.set(5, 7, 2, "decorated_pot"), d.set(4, 7, 2, "lantern")
d.set(4, 6, 3, stairs("dark_oak", "north"))
for x in (3, 5):                                                 # Cloth over the back
    d.set(x, 4, 0, "black_wall_banner[facing=north]")
d.set(7, 3, 0, None)
d.set(0, 4, 4, "gray_wall_banner[facing=west]"), d.set(0, 4, 2, "black_wall_banner[facing=west]")

d.save()
