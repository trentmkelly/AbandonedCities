"""The painter's chalet: one tall studio with a north window and a bed in the gallery. Every picture shows the same mountain; the last one, on the
gable itself, was never finished."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalet_kit import *

d = plot("chalet_2", "Painter's chalet", type="chalet")
PLASTER = CREAM
T = lambda colour: colour + "_terracotta"

# ---------------------------------------------------------------- Base and cellar
d.box(1, -4, 2, 12, 0, 14, "foundation")
d.box(1, 0, 14, 12, 0, 14, "paving_2")
d.box(7, 0, 15, 9, 0, 16, "cobbles")
d.box(12, 0, 2, 15, 0, 14, "cobbles")
d.box(13, -4, 2, 15, -1, 14, "foundation")
shell(d, 2, 3, 11, 13, [5], 8, low=PLASTER)
d.box(7, 5, 4, 10, 5, 12, "air")
d.box(3, 0, 4, 10, 0, 12, "floor")
cellar(d, 3, 4, 10, 12)

# ---------------------------------------------------------------- Roof
roof = Roof(d, 0, 1, 13, 15, 8, ridge="x")
roof.gable(2, 4, 12, 8, lambda c, h: "wood")
roof.gable(11, 4, 12, 8, lambda c, h: PLASTER)
roof.beams([3, 8, 13])
for c in (6, 10):
    roof.beams([c], 0, 2)
    roof.beams([c], 11, 13)
for x in (0, 13):
    d.set(x, 12, 8, "wood_fence")

# ---------------------------------------------------------------- Stairs: down to the pictures, up to the gallery
flight(d, 6, -3, 10, "north", 4, "cobblestone", "foundation")
flight(d, 6, 1, 11, "north", 5, clear=4)
d.box(5, 1, 7, 5, 3, 10, "wood")
d.box(5, 4, 7, 5, 4, 8, "wood")
for z, top in ((10, 2), (9, 3), (8, 4), (7, 5)):
    d.box(7, 1, z, 7, top - 1, z, "wood")
d.box(6, 5, 4, 6, 5, 6, "floor")
for z in range(7, 12):
    d.set(5, 6, z, "wood_fence")
d.box(5, 5, 12, 6, 5, 12, "floor")
for z in (4, 5, 6, 12):
    d.set(6, 6, z, board("east"))
d.box(5, 5, 7, 5, 5, 12, log(axis="z"))

# ---------------------------------------------------------------- The great window to the north, and glass in the roof
d.box(7, 2, 3, 10, 7, 3, "glass_pane")
d.box(7, 5, 3, 10, 5, 3, log(axis="x"))
d.box(6, 1, 3, 6, 8, 3, log())
d.box(7, 1, 2, 10, 1, 2, slab("trim", top=True))
for x in range(7, 11):
    for z in (5, 6):
        d.set(x, roof.at(z), z, "glass")
window(d, "north", 3, 4, 4, 6, 7, shutter="mangrove")

# ---------------------------------------------------------------- Front: every window with another colour round it
doorway(d, "south", 13, 8, frame=T("yellow"))
window(d, "south", 13, 4, 5, 2, 3, frame="light_blue_concrete", shutter="warped", box=True)
window(d, "south", 13, 10, 10, 2, 3, frame=T("orange"), shutter="mangrove", box=True)
window(d, "south", 13, 4, 4, 7, 7, frame=None, shutter="mangrove", sill=False)
window(d, "south", 13, 7, 9, 6, 7, frame=None, shutter="warped")
lamp(d, 8, 4, 14)
d.set(8, 5, 14, slab("wood"))
d.set(7, 4, 14, slab("wood", top=True))
d.set(9, 4, 14, slab("wood", top=True))
window(d, "west", 2, 6, 7, 2, 3, frame=T("lime"), shutter="warped")
window(d, "west", 2, 10, 10, 2, 3, frame=T("magenta"), shutter="mangrove")
balcony(d, "west", 2, 4, 12, 5, posts=(8,))
d.door(2, 6, 8, "east", "wood")
window(d, "west", 2, 5, 6, 7, 7, frame=None, shutter=None, sill=False)
window(d, "west", 2, 10, 11, 7, 7, frame=None, shutter=None, sill=False)
firewood(d, 1, 3, 1, 5, 1, 3, "x")
firewood(d, 1, 12, 1, 13, 1, 2, "x", neat=False)

# ---------------------------------------------------------------- The picture on the east gable: sky, sun, two peaks. Down on the left somebody stopped
SKY, FAR, ROCK, ICE, SUN = "light_blue_wool", "cyan_wool", "cyan_terracotta", "white_wool", "orange_concrete"
for z in range(3, 14):
    for y in range(1, roof.at(z)):
        left = 13 - z                                              # As seen from the east
        first, second = 9 - abs(left - 4) * 1.3, 7 - abs(left - 8) * 1.2
        peak = max(first, second)
        block = ICE if y <= peak and y > peak - 2.2 and y > 4 else ROCK if y <= peak else SUN if math.hypot(left - 8.6, (y - 8.4) * 1.1) < 1.3 else SKY
        if block == ROCK and (left > 4 if first >= second else left > 8):
            block = "blue_terracotta"                              # The side in the shade
        if y == 1:
            block = "foundation"
        elif y < 4 and block == SKY:
            block = FAR
        if left + y * 0.8 > 6.6 or y == 1:
            d.set(11, y, z, block)
        else:
            d.set(11, y, z, PLASTER)
for z in (3, 13):
    d.box(11, 1, z, 11, 8, z, lambda x, y, z: "trim" if y < 5 else log())
for x, z in ((12, 10), (12, 11), (12, 12)):                        # The scaffold
    for y in range(1, 4):
        d.set(x, y, z, "scaffolding[bottom=false,distance=0]")
d.set(12, 4, 10, "blue_candle[candles=2,lit=false]")
d.set(13, 1, 9, "water_cauldron[level=2]")
d.set(13, 1, 12, "light_blue_wool")
d.set(13, 1, 13, "blue_wool")
d.set(14, 1, 11, stairs("wood", "east"))                           # A chair to judge it from
d.set(13, 1, 10, "blue_carpet")
d.set(15, 1, 5, "wood_fence")
d.set(15, 2, 5, "flower_pot")

# ---------------------------------------------------------------- Under the gallery: stove, kitchen, a table for one
chimney(d, 3, 4, 4, 4, 1, 13, block="foundation")
stove(d, 4, 1, 5, "south", tile="white_glazed_terracotta", rim="blue_terracotta", top="smooth_quartz_slab[type=bottom]")
d.box(3, 1, 4, 4, 11, 4, "foundation")
d.set(3, 1, 5, "blast_furnace[facing=south,lit=false]")
d.set(4, 1, 5, T("blue"))
d.box(3, 2, 5, 4, 2, 5, "white_glazed_terracotta")
d.box(3, 3, 5, 4, 3, 5, "smooth_quartz_slab[type=bottom]")
d.set(3, 1, 7, "smoker[facing=east,lit=false]")
d.set(3, 1, 8, "barrel[facing=east]")
d.set(3, 2, 8, "brown_candle[candles=3,lit=false]")
d.set(3, 1, 9, "water_cauldron[level=1]")
d.loot(3, 1, 10, "kitchen", "east")
d.set(3, 1, 12, "wood_fence")
d.set(3, 2, 12, "yellow_carpet")
d.set(4, 1, 12, stairs("wood", "east"))
boots(d, [(7, 12)])
d.set(9, 1, 12, "wood_fence")
d.set(9, 2, 12, "red_carpet")                                      # A coat over the post

# ---------------------------------------------------------------- The studio
for x, z, colour in ((7, 5, "light_blue"), (8, 7, "orange"), (9, 8, "white"), (8, 5, "blue"), (10, 6, "yellow"), (9, 10, "light_blue")):
    d.set(x, 1, z, colour + "_carpet")
for x in (8, 9, 10):                                               # The easel, and the mountain on it
    d.set(x, 1, 6, "wood_fence")
canvas(d, "south", 6, 8, 2, [[SKY, ICE, SUN], [ROCK, ICE, ROCK]])
d.set(8, 1, 8, slab("wood"))   # The stool
d.set(10, 1, 8, "barrel[facing=up]")
d.set(10, 2, 8, "red_candle[candles=4,lit=false]")
d.set(10, 1, 9, "barrel[facing=up]")
d.set(10, 2, 9, "yellow_candle[candles=3,lit=false]")
d.set(10, 1, 10, "red_concrete")
d.set(10, 2, 10, "blue_carpet")
d.set(10, 1, 4, "birch_trapdoor[facing=west,half=bottom,open=true]")
d.set(9, 1, 4, "birch_trapdoor[facing=south,half=bottom,open=true]")
d.set(8, 1, 4, "birch_trapdoor[facing=south,half=bottom,open=true]")
d.set(7, 1, 4, "flower_pot")
for y, blocks in ((3, ("potted_blue_orchid", "potted_dandelion", "potted_poppy")),):
    for i, block in enumerate(blocks):
        d.set(10, y, 9 + i, slab("wood", top=True))
        d.set(10, y + 1, 9 + i, block)
d.set(8, 7, 9, LAMP)
d.box(8, 8, 9, 8, 10, 9, "iron_chain[axis=y]")

# ---------------------------------------------------------------- The gallery
d.bed(3, 6, 11, "south", "orange")
d.set(4, 6, 12, "barrel[facing=up]")
d.set(4, 7, 12, "white_candle[candles=1,lit=false]")
d.set(3, 6, 10, "chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]")
d.set(3, 6, 5, "loom[facing=south]")
d.loot(3, 6, 6, "home", "east")
d.box(4, 6, 7, 4, 6, 10, "orange_carpet")

# ---------------------------------------------------------------- The cellar: the same mountain, six times, later and later in the day
HOURS = [("light_blue_wool", "white_wool", "cyan_terracotta"), ("yellow_terracotta", "white_wool", "blue_terracotta"), ("orange_terracotta", "pink_wool", "purple_terracotta"),
         ("purple_terracotta", "light_gray_wool", "blue_terracotta"), ("black_wool", "gray_wool", "black_terracotta"), ("white_concrete", "white_concrete", "white_concrete")]
spots = [("east", 2, 5), ("east", 2, 9), ("north", 13, 4), ("north", 13, 7), ("west", 11, 9), ("west", 11, 5)]
for (side, plane, a), (sky, ice, rock) in zip(spots, HOURS):
    canvas(d, side, plane, a, -2, [[sky, ice, sky], [ice, rock, ice]])
d.set(8, -3, 8, slab("wood"))                                      # Somebody sat here and looked
d.set(8, -3, 9, "candle[candles=3,lit=false]")
for x in (3, 4):
    d.set(x, -3, 4, "barrel[facing=up]")
d.set(3, -2, 4, "barrel[facing=south]")
d.loot(10, -3, 4, "treasure", "south")
d.set(9, -3, 4, "birch_trapdoor[facing=south,half=bottom,open=true]")
d.set(8, -3, 4, "birch_trapdoor[facing=south,half=bottom,open=true]")
d.set(7, 0, 8, LAMP)

roof.cover(3)
drifts(d, lambda x, z: 7 <= x <= 9 and z > 13 or x > 11 and 9 <= z <= 13)
d.save()
