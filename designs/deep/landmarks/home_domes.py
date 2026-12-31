import math

from homely import *
from kit import Design

# Four domes that grew into each other like bubbles. Under the largest, which is glass between twisting ribs, lies a garden that still
# holds its air. The way in is under water: down through the floor of the living room and up through the pond.
S = 15
d = Design("home_domes", "House of domes", type="home", size=S, world="deep")


def bubble(cx, cz, radius, middle, height):
    """The blocks of an egg that stands in the ground, and those of the room in it."""
    body = {(x, y, z) for x in range(S) for z in range(S) for y in range(1, 14)
            if ((x - cx) ** 2 + (z - cz) ** 2) / radius ** 2 + ((y - middle) / height) ** 2 <= 1}
    hollow = {(x, y, z) for x, y, z in body if (x, y + 1, z) in body and all((x + a, y, z + b) in body for a, b in SIDES.values())
              and (y == 1 or (x, y - 1, z) in body)}
    return body, hollow


GARDEN, LIVING, BATH, EGG = (6, 6, 5.4, 4, 7.4), (11, 11, 3.35, 3, 3.6), (3, 12, 2.4, 2.2, 2.4), (11.5, 3.5, 2.65, 4, 5.4)
garden, under_glass = bubble(*GARDEN)
living, in_living = bubble(*LIVING)
bath, in_bath = bubble(*BATH)
egg, in_egg = bubble(*EGG)

ground(d, lambda x, z, r: "grass" if r > 8.6 else "cobbles" if (x + z) % 7 == 0 and r > 6 else "paving")


def around(x, z, of):
    return math.atan2(z - of[1], x - of[0]) / (2 * math.pi)


# The small ones first, so that the shell of the garden stays whole where they meet
for x, y, z in egg - in_egg:
    slit = abs(x - 11.5) < 1 or abs(z - 3.5) < 1
    d.set(x, y, z, "light_blue_stained_glass" if slit and 3 < y < 9 else "wall")
for x, y, z in bath - in_bath:
    d.set(x, y, z, "roof" if y > 3 and math.hypot(x - 3, z - 12) < .8 else "wall")
for x, y, z in living - in_living:
    far = math.hypot(x - 11, z - 11)
    d.set(x, y, z, "light_blue_stained_glass" if far < 1.5 and y > 4 else "wall")
for x, y, z in in_egg | in_bath | in_living:
    d.clear(x, y, z, x, y, z)
    if y == 1:
        d.set(x, 0, z, "floor")
for x, y, z in garden - under_glass:
    a = around(x, z, GARDEN) * 2 * math.pi
    petal = 2.2 + 6 * abs(math.cos(2 * a)) ** 1.6
    d.set(x, y, z, "roof" if y > 10 and math.hypot(x - 6, z - 6) < 1.2 else "light_blue_stained_glass" if y > 10 else "wall" if y <= petal else "light_blue_stained_glass")
for at in under_glass:
    d.set(*at, "air")
d.set(6, 12, 6, "waxed_copper_block")
d.set(6, 13, 6, "amethyst_cluster[facing=up]")
for side, (a, b) in SIDES.items():
    d.set(6 + 2 * a, 12, 6 + 2 * b, None)
    d.set(6 + a, 12, 6 + b, stairs("roof", opposite(side)))

# ---- Doors, and the passage from the living room to the egg
d.clear(10, 1, 13, 12, 3, 14)
d.set(10, 3, 14, stairs("trim", "west", top=True))
d.set(12, 3, 14, stairs("trim", "east", top=True))
d.clear(4, 1, 12, 5, 3, 13)
d.set(5, 3, 13, stairs("trim", "south", top=True))
for z in (5, 6, 7, 8, 9):
    for x in (12, 13):
        d.clear(x, 1, z, x, 3, z)
        d.set(x, 0, z, "floor")
        if 5 < z < 9:
            d.set(x, 4, z, "roof")
    if 5 < z < 9:
        d.box(14, 1, z, 14, 3, z, "light_blue_stained_glass" if z == 7 else "wall")
        d.set(14, 4, z, stairs("roof", "west"))
d.box(13, 1, 5, 13, 3, 5, "wall")
d.box(14, 1, 9, 14, 3, 9, "wall")

# ---- Down through the floor of the passage, below the garden, and up through the pond
d.box(4, -4, 4, 14, -1, 8, "foundation")
d.dig(5, -3, 5, 7, -1, 7)
d.dig(7, -3, 6, 13, -1, 7)
for x, y, z in in_living:
    if y == 1:
        d.set(x, 0, z, "accent" if (x + z) % 2 else "floor")
for x, y, z in under_glass:
    if y == 1:
        d.set(x, 0, z, "trim" if max(abs(x - 6), abs(z - 6)) == 2 else "grass_block")
d.dig(5, 0, 5, 7, 0, 7)
for x, z in ((6, 6), (9, 6), (12, 6)):
    d.set(x, -4, z, "sea_lantern")
for x in (12, 13):
    d.dig(x, 0, 6, x, 0, 7)
    flap(d, x, 0, 7, "south", open=False, half="top")
    flap(d, x, 1, 6, "north", open=True)

# ---- The garden
SUN = "ochre_froglight"
d.set(6, 10, 6, "waxed_copper_chain[axis=y]")
d.set(6, 9, 6, SUN)
for side, (a, b) in SIDES.items():
    d.set(6 + a, 9, 6 + b, f"end_rod[facing={side}]")
d.set(6, 8, 6, "end_rod[facing=down]")
d.box(3, 1, 3, 3, 4, 3, None)
d.box(4, 1, 3, 4, 5, 3, "cherry_log[axis=y]")
for x, y, z in under_glass:
    far = math.sqrt((x - 4) ** 2 + (z - 3.6) ** 2 + ((y - 5.6) * 1.25) ** 2)
    if far < 2.4 and d.get(x, y, z) == "air":
        d.set(x, y, z, leaves("cherry"))
# A swing hangs from the crown of the dome
for z in (7, 8):
    d.box(3, 3, z, 3, 8, z, "waxed_copper_chain[axis=y]")
    d.set(3, 2, z, slab("warped"))
    d.set(3, 9, z, "wall")
# The table still laid
d.set(8, 1, 8, "warped_fence")
d.set(8, 2, 8, "white_carpet")
d.set(9, 1, 8, None)
seat(d, 8, 1, 9, "north", "warped")
seat(d, 9, 1, 8, "west", "warped")
d.set(7, 1, 9, "waxed_chiseled_copper")
d.set(7, 2, 9, "cake")
# A bed among the flowers
d.bed(9, 1, 4, "north", "cyan")
d.set(8, 1, 3, "waxed_chiseled_copper")
d.set(8, 2, 3, "white_candle[candles=3,lit=true]")
d.loot(9, 1, 5, "home", "west")
flowers = ["pink_tulip", "allium", "blue_orchid", "azure_bluet", "short_grass", "white_tulip", "short_grass", "azalea", "oxeye_daisy", "wildflowers[flower_amount=4]"]
for i, (x, y, z) in enumerate(sorted(at for at in under_glass if at[1] == 1)):
    if d.get(x, 1, z) == "air" and d.get(x, 0, z) == "grass_block" and (x, z) not in ((3, 7), (3, 8), (4, 9), (9, 7), (9, 9)):
        d.set(x, 1, z, flowers[(x * 3 + z * 7) % len(flowers)])

# ---- The living room
crystal(d, 13, 2, 12)
for at, block in (((9, 2, 10), "smoker[facing=east]"), ((9, 2, 11), "waxed_cut_copper"), ((9, 2, 12), "water_cauldron[level=3]"), ((9, 3, 11), "decorated_pot[facing=east]"),
                  ((12, 1, 12), slab("waxed_cut_copper", top=True)), ((12, 1, 11), slab("waxed_cut_copper", top=True)), ((12, 2, 12), "sea_pickle[pickles=3]"),
                  ((13, 2, 11), "loom[facing=west]"), ((13, 3, 11), "white_wool"), ((11, 5, 11), "waxed_copper_chain[axis=y]"), ((11, 4, 11), "sea_lantern")):
    if at in in_living:
        d.set(*at, block)
    else:
        print("not in the living room", at)
seat(d, 12, 1, 10, "south", "warped")
d.loot(13, 2, 10, "workshop", "west")

# ---- The bath
for x, y, z in in_bath:
    if y == 1:
        d.set(x, 0, z, "sea_lantern" if (x, z) == (3, 12) else "light_blue_concrete")
d.set(2, 2, 12, "waxed_copper_block")
d.set(2, 3, 12, "waxed_lightning_rod[facing=east]")

# ---- The egg: a child sleeps up under its point
d.bed(10, 3, 3, "south", "magenta")
golem(d, 13, 3, 3, "west")
d.set(13, 3, 4, "yellow_wool")
d.set(13, 4, 4, slab("cyan_wool"))
books(d, 11, 3, 2, "south", (0, 1, 4))
d.set(12, 3, 2, "waxed_chiseled_copper")
d.set(12, 4, 2, GLOW)
d.set(11, 0, 3, "sea_lantern")
d.set(12, 8, 4, "waxed_copper_chain[axis=y]")
d.set(12, 7, 4, "waxed_copper_chain[axis=y]")
d.set(12, 6, 4, "amethyst_cluster[facing=down]")
d.save()
