from cosy import *

# Far too many children. A big room below, a room full of beds above, a round tower with nothing but stairs in it, and three ways down:
# the stairs, the ladder and the slide
S = 15
d = Design("home_children", "House of many children", type="home", size=S, world="hidden")
LOW, HIGH = rect(1, 1, 9, 8), rect(1, 1, 9, 5)
TX, TZ = 11, 4
TOWER = disc(TX, TZ, 2.4)
YELLOW = "bamboo_mosaic"

d.box(0, 0, 0, 14, 0, 14, lambda x, y, z: "floor" if (x, z) in LOW | TOWER else "paving" if x in (6, 7, 8) and z > 8 else "grass")
fill(d, rim(LOW), 1, 3, "wall")
fill(d, LOW, 4, 4, "flat_roof")
fill(d, rim(LOW), 4, 4, "trim")
fill(d, HIGH, 4, 4, "floor")
fill(d, rim(HIGH), 5, 7, "wall")
fill(d, HIGH, 8, 8, "flat_roof")
fill(d, rim(HIGH), 8, 8, "trim")

# ---- The tower: one turn of the stair for every storey, and a lookout under a copper cap
fill(d, rim(TOWER), 1, 10, "accent")
fill(d, TOWER - rim(TOWER), 1, 10, None)
for x, z in TOWER - rim(TOWER):
    for y in range(1, 12):
        d.blocks.pop((x, y, z), None)
d.box(TX, 1, TZ, TX, 10, TZ, "wood_log[axis=y]")
for base in (0, 4):
    for i, (x, z, side) in enumerate(((10, 3, "north"), (11, 3, "east"), (12, 3, "east"), (12, 4, "south"))):
        d.set(x, base + 1 + i, z, stairs("trim", side))
        if i:
            d.set(x, base + i, z, stairs("trim", opposite(side), top=True))
    for x, z in ((12, 5), (11, 5), (10, 5), (10, 4)):
        d.set(x, base + 4, z, "floor")
for y in (1, 5, 9):
    d.clear(9, y, 4, 9, y + 1, 4)
    if y < 9:
        d.set(9, y + 2, 4, slab("trim", top=True))
rings(d, TX, TZ, 11, [(3.2, .5), (2.4, 1.5), (1.5, 2), (.5, 2.5)])
for x, z, side in ((11, 2, "north"), (13, 4, "east"), (11, 6, "south")):
    d.clear(x, 9, z, x, 10, z)
    d.set(x, 9, z, "waxed_copper_bars")
for y, x, z, colour in ((2, 13, 4, "orange"), (3, 11, 2, "yellow"), (5, 11, 6, "red"), (7, 13, 4, "yellow"), (6, 11, 2, "orange"), (2, 11, 6, "yellow"), (7, 11, 6, "orange")):
    d.set(x, y, z, colour + "_stained_glass")
d.set(TX, 10, TZ, LAMP)

# ---- Windows: none of them match, and half are low enough for the small ones
for x, y, z, side, colour in ((3, 2, 8, "south", "orange"), (5, 1, 8, "south", "yellow"), (1, 2, 3, "west", "yellow"), (1, 1, 6, "west", "red"), (3, 2, 1, "north", "orange"), (7, 2, 1, "north", "yellow"), (5, 3, 1, "north", "red"),
                              (2, 6, 5, "south", "yellow"), (4, 5, 5, "south", "red"), (6, 6, 5, "south", "orange"), (3, 6, 1, "north", "yellow"), (6, 5, 1, "north", "orange"), (1, 6, 3, "west", "orange")):
    window(d, x, y, z, side, glass=colour + "_stained_glass_pane", sill="trim" if y in (2, 6) and side != "south" else None)
window(d, 9, 2, 7, "east")

# ---- The front door, with a small one next to it
d.clear(7, 1, 8, 7, 2, 8)
d.door(7, 1, 8, "north", open=True)
d.set(7, 3, 8, "yellow_stained_glass")
d.clear(8, 1, 8, 8, 1, 8)
d.set(8, 1, 8, "wood_trapdoor[facing=south,half=bottom,open=true]")
for x in (6, 9):
    d.set(x, 3, 9, stairs("roof", "east" if x == 6 else "west", top=True))
d.box(7, 3, 9, 8, 3, 9, slab("roof", top=True))
d.set(9, 2, 9, LAMP)

# ---- The deck on the low roof
for x, z in rim(LOW):
    if z > 5:
        d.set(x, 5, z, "wall" if (x + z) % 2 else "trim")
        d.set(x, 6, z, slab("roof"))
d.clear(8, 5, 5, 8, 6, 5)
d.door(8, 5, 5, "south", open=True)
d.set(8, 7, 5, "yellow_stained_glass")
# The slide, all yellow
d.clear(3, 5, 8, 3, 6, 8)
track = [(3, 9), (3, 10), (3, 11), (3, 12), (4, 12), (5, 12), (5, 13)]
for i, (x, z) in enumerate(track):
    halves = 9 - i                                          # height of its surface in half blocks
    y = (halves - 1) // 2
    d.set(x, y, z, slab(YELLOW) if halves % 2 else YELLOW)
    if halves % 2 and y > 1:
        d.set(x, y - 1, z, slab(YELLOW, top=True))
for x, z, y in ((3, 10, 2), (3, 12, 2)):
    d.box(x, 1, z, x, y, z, "wood_fence")
d.set(5, 0, 14, "grass")
d.set(5, 1, 14, "moss_carpet")
# The ladder on the west side
for y in range(1, 5):
    d.set(0, y, 7, "ladder[facing=west]")
d.clear(1, 5, 7, 1, 6, 7)
# A ring of numbers to hop on, a ball, a horse
for x, z, colour in ((5, 7, "white"), (6, 7, "orange"), (6, 6, "yellow"), (7, 7, "white"), (5, 6, "brown")):
    d.set(x, 5, z, colour + "_carpet")
d.set(2, 5, 6, "red_wool")
d.set(4, 5, 6, stairs("wood", "west"))
d.set(8, 5, 7, "note_block")

# ---- The high roof: small clothes, and a garden that is mostly mud
for x, z in rim(HIGH):
    if (x, z) != (9, 4):
        d.set(x, 9, z, slab("roof"))
washing(d, 2, 3, 8, 3, 9, ("orange", "white", "yellow", "red", "brown"))
d.clear(8, 9, 3, 8, 10, 3)
d.box(7, 9, 3, 7, 10, 3, "wood_fence")
for x in range(2, 7):
    d.set(x, 8, 2, "grass" if x % 2 else "mud")
    if x % 2:
        bed_of(d, x, 8, 2, ["torchflower", "azalea", "fern"], 1)
d.set(8, 9, 2, "composter[level=2]")

# ---- Below: one kitchen, one enormous table
stove(d, 2, 1, 2, "south")
stove(d, 3, 1, 2, "south")
d.set(4, 1, 2, slab("wood", top=True))
d.set(4, 2, 2, "cake[bites=6]")
d.set(5, 1, 2, "barrel[facing=up]")
d.set(5, 2, 2, "decorated_pot[facing=south]")
d.loot(6, 1, 2, "pantry", "south")
d.set(7, 1, 2, "barrel[facing=south]")
d.set(8, 1, 2, "water_cauldron[level=3]")
shelf(d, 4, 3, 2, "south")
shelf(d, 7, 3, 2, "south")
for x in range(3, 7):
    table(d, x, 1, 5)
for x, top in ((3, "cake[bites=4]"), (4, candles(4)), (5, "yellow_carpet"), (6, "decorated_pot[facing=south]")):
    d.set(x, 2, 5, top)
for x in range(3, 7):
    if x != 5:
        seat(d, x, 1, 4, "south")
    if x != 4:
        seat(d, x, 1, 6, "north")
d.set(4, 1, 7, stairs("wood", "east"))                      # this one fell over
seat(d, 2, 1, 5, "east")
d.set(2, 1, 7, "orange_wool")
d.set(2, 2, 7, "yellow_wool")
d.set(3, 1, 7, "red_wool")
d.set(8, 1, 6, "yellow_wool")
d.life(7, 1, 4, "copper_golem")
for x, z, c in ((7, 6, "orange"), (7, 5, "brown"), (8, 5, "orange"), (8, 4, "brown"), (7, 7, "brown"), (8, 7, "orange")):
    d.set(x, 1, z, c + "_carpet")
d.set(5, 3, 5, "lantern[hanging=true]")
d.set(3, 3, 3, "lantern[hanging=true]")
tapestry(d, 8, 3, 3, "west", "yellow")

# ---- Above: beds, and beds on top of beds
for x, low, high in ((2, "yellow", "red"), (4, "orange", "white"), (6, "brown", "yellow")):
    d.bed(x, 5, 2, "east", low)
    d.box(x, 6, 2, x + 1, 6, 2, slab("wood", top=True))
    d.bed(x, 7, 2, "east", high)
d.box(8, 5, 2, 8, 7, 2, "ladder[facing=west]")
d.set(2, 5, 4, "barrel[facing=up]")
d.set(2, 6, 4, candles(1, "orange"))
d.bed(4, 5, 4, "west", "orange")
d.loot(5, 5, 4, "home", "north")
d.set(6, 5, 4, "white_wool")
for x, c in ((3, "yellow"), (5, "orange"), (6, "red"), (7, "yellow")):
    d.set(x, 5, 3, c + "_carpet")
d.set(6, 7, 4, "lantern[hanging=true]")

# ---- The den: a hill of moss with a room in it that grown-ups are not supposed to know about
DX, DZ = 11, 11
for x in range(8, 15):
    for z in range(8, 15):
        n = math.hypot(x - DX, z - DZ)
        if n <= 3.3:
            for y in range(1, 5):
                if n <= (3.3, 3.2, 2.4, 1.2)[y - 1]:
                    d.set(x, y, z, "grass")
d.clear(DX - 1, 1, DZ - 1, DX + 1, 2, DZ + 1)
d.clear(8, 1, DZ, 9, 1, DZ)
d.clear(8, 1, DZ, 9, 2, DZ)
d.clear(DX, 1, 8, DX, 2, 9)
d.box(DX - 1, 0, DZ - 1, DX + 1, 0, DZ + 1, "packed_mud")
for x, z, c in ((10, 10, "orange"), (11, 10, "yellow"), (10, 11, "yellow"), (11, 11, "red"), (11, 12, "orange")):
    d.set(x, 1, z, c + "_carpet")
d.set(12, 1, 12, "yellow_wool")
d.set(12, 1, 11, "barrel[facing=up]")
d.set(12, 2, 11, candles(2, "yellow"))
d.loot(12, 1, 10, "home", "west")
d.set(10, 1, 12, "quartz_slab[type=bottom]")                # the best thing in the collection
d.set(12, 2, 12, LAMP)
for x, z in rect(8, 8, 14, 14):
    top = max((y for y in range(0, 5) if d.get(x, y, z) == "grass"), default=None)
    if top and d.get(x, top + 1, z) is None:
        bed_of(d, x, top, z, ["short_grass", "fern", "torchflower", "flowering_azalea", "short_grass", "moss_carpet"], .6)
d.set(DX, 4, DZ, "grass")
d.set(DX, 5, DZ, "wood_fence")
d.set(DX, 6, DZ, "orange_banner[rotation=2]")

# ---- Green over the edges, where the small ones cannot pull it off
for x, y, z, n in ((10, 5, 8, 2), (0, 8, 2, 4), (0, 8, 4, 3), (4, 8, 0, 3), (8, 8, 0, 4), (0, 5, 6, 0), (6, 5, 9, 0), (9, 5, 9, 0)):
    if d.get(x, y, z) is None:
        planter(d, x, y, z, n)

# ---- In front: a sandpit, and a swing on a beam from the house
for x, z in rect(0, 12, 1, 14):
    d.set(x, 0, z, "sand")
d.set(0, 1, 13, "flower_pot")
d.set(1, 1, 14, "sand")
d.box(1, 1, 11, 1, 3, 11, "wood_log[axis=y]")
d.box(1, 4, 9, 1, 4, 11, log("wood_beam", "z"))
d.box(1, 2, 10, 1, 3, 10, "waxed_copper_chain[axis=y]")
d.set(1, 1, 10, slab("wood", top=True))
for x, z in rect(0, 0, 14, 14):
    if d.get(x, 0, z) == "grass" and (x, z) not in track + [(5, 14), (0, 7), (11, 8), (11, 7), (4, 13)]:
        bed_of(d, x, 0, z, ["short_grass", "short_grass", "torchflower", "azalea", "fern"], .4)
finish(d, deck=(5, 5, 7), roof=(5, 9, 4), beds=(7, 5, 4), den=(11, 1, 11), lookout=(11, 9, 5))
