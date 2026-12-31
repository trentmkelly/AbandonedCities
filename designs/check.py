"""Looks for mistakes in a design: blocks that do not exist, things that float, rooms nobody can walk into."""
import collections
import functools
import glob
import json
import os
import re
import zipfile

from kit import JOBS, LIFE, LOOT, NOT_FULL, ROLES, SIDES, UNSEEN, split

DEEPEST = -6
# The Nether has a roof
HIGHEST = {"overworld": 110, "town": 60, "outpost": 24, "nether": 62}
# Share of the outside that should be made of roles
ROLE_SHARE = {"overworld": 0.7, "town": 0.6, "outpost": 0.5, "nether": 0.7}
PASSABLE = re.compile(r"^(air|water|cobweb|bush|fern|large_fern|leaf_litter|redstone_wire|tripwire_hook|lever|sugar_cane|bamboo|moss_carpet|end_rod|pointed_dripstone"
                      r"|dandelion|poppy|cornflower|azure_bluet|oxeye_daisy|allium|lily_of_the_valley|lilac|peony|wildflowers|sea_pickle|scaffolding|tripwire|hanging_roots|glow_lichen|flower_pot|dead_bush)$"
                      r"|_carpet$|_door$|_fence_gate$|_button$|_plate$|_sign$|_banner$|torch$|rail$|^ladder|vine$|_grass$|_bush$|_sapling$|_tulip$|_mushroom$|_coral$|_coral_fan$|_shelf$|_rod$|_petals$|^life:")
CLIMBABLE = re.compile(r"^(ladder|vine|scaffolding)$")
FALLS = re.compile(r"^(sand|red_sand|gravel|suspicious_sand|suspicious_gravel|.*_concrete_powder|.*anvil)$")
GLOWS = re.compile(r"^(torch|wall_torch|soul_torch|soul_wall_torch|lantern|soul_lantern|glowstone|sea_lantern|shroomlight|jack_o_lantern|campfire|end_rod|beacon|.*froglight|copper_torch|copper_wall_torch|copper_lantern|lava|fire|magma_block)$")


def client():
    found = os.environ.get("MINECRAFT_CLIENT") or next(iter(glob.glob(os.path.expanduser("~/.gradle/caches/fabric-loom/26.4.1/minecraft-client.jar"))), None)
    if not found:
        raise SystemExit("Set MINECRAFT_CLIENT to a Minecraft 26.4.1 client jar; block names are checked against it")
    return found


@functools.lru_cache(None)
def shapes(name):
    """The properties of a block and their possible values, or None if there is no such block."""
    try:
        states = json.loads(jar().read(f"assets/minecraft/blockstates/{name}.json"))
    except KeyError:
        return None
    result = collections.defaultdict(set)

    def learn(when):
        for key, value in when.items():
            if key in ("OR", "AND"):
                for each in value:
                    learn(each)
            else:
                result[key].update(str(value).split("|"))

    for variant in states.get("variants", {}):
        for pair in filter(None, variant.split(",")):
            key, value = pair.split("=")
            result[key].add(value)
    for part in states.get("multipart", []):
        learn(part.get("when", {}))
    return result


@functools.lru_cache(None)
def jar():
    return zipfile.ZipFile(client())


def problem(block):
    """What is wrong with a block's name or state, or None."""
    name, state = split(block)
    if name.startswith("loot:"):
        return None if name[5:] in LOOT and state.get("facing") in SIDES else "is not a chest we know"
    if name.startswith("life:"):
        _, kind, job = name.split(":")
        return None if kind in LIFE and job in JOBS else "is nobody we know"
    if name == "air":
        return None
    known = shapes(ROLES.get(name, name))
    if known is None:
        return "is neither a role nor a Minecraft block"
    for key, value in state.items():
        if key in UNSEEN or key in SIDES and value in ("true", "false", "none", "low", "tall") and (NOT_FULL.search(name) or known.keys() & SIDES.keys()):
            continue
        if not known:
            continue  # Banners and heads, which the game draws in another way
        if key not in known:
            return f"has no property '{key}', only {sorted(known)}"
        if value not in known[key] and value not in ("true", "false"):
            return f"cannot have {key}={value}, only {sorted(known[key])}"
    return None


class Walker:
    """Moves like a player, on whole and half blocks. Feet are measured in halves."""

    def __init__(self, design):
        self.blocks, self.size = design.blocks, design.size
        # Huts on a bridge have nothing but water under them
        self.ground = "air" if design.type.endswith("_hut") else "grass"
        self.names = {block: split(block)[0] for block in set(design.blocks.values())}

    def at(self, x, y, z):
        block = self.blocks.get((x, y, z))
        return block if block is not None else self.ground if y <= 0 else "air"

    @functools.lru_cache(None)
    def height(self, block):
        """0 if you can walk through it, else how many halves high it stands. 3 is too high to step onto."""
        name, state = split(block)
        if PASSABLE.search(name) or name.endswith("_trapdoor") and (state.get("open") == "true" or state.get("half", "bottom") == "bottom"):
            return 0
        if name.endswith("_slab") and state.get("type", "bottom") == "bottom" or name.endswith("_bed") or name == "snow":
            return 1
        if name.endswith("_fence") or name.endswith("_wall"):
            return 3
        return 2

    def climbs(self, x, y, z):
        return bool(CLIMBABLE.search(split(self.at(x, y, z))[0]))

    @functools.lru_cache(None)
    def stands(self, x, feet, z):
        if self.climbs(x, feet // 2, z):
            return True
        y = (feet - 1) // 2
        height = self.height(self.at(x, y, z))
        return 0 < height < 3 and y * 2 + height == feet and self.clear(x, feet, z, 4)

    def clear(self, x, feet, z, halves):
        y = feet // 2
        while y * 2 < feet + halves:
            height = self.height(self.at(x, y, z))
            if height and y * 2 + height > feet:
                return False
            y += 1
        return True

    def steps(self, x, feet, z):
        for dx, dz in SIDES.values():
            nx, nz = x + dx, z + dz
            if 0 <= nx < self.size and 0 <= nz < self.size:
                for to in range(feet + 2, feet - 7, -1):
                    if self.stands(nx, to, nz) and self.clear(nx, max(feet, to), nz, 4) and self.clear(x, feet, z, max(4, to - feet + 4)):
                        yield nx, to, nz
                        break
        y = feet // 2
        if self.climbs(x, y, z):
            yield x, (y + 1) * 2, z
        if self.climbs(x, y - 1, z):
            yield x, (y - 1) * 2, z

    def walk(self, starts):
        seen = set(starts)
        queue = collections.deque(seen)
        while queue:
            for step in self.steps(*queue.popleft()):
                if step not in seen and (self.stands(*step) or self.climbs(step[0], step[1] // 2 - 1, step[2]) or self.climbs(step[0], step[1] // 2, step[2])):
                    seen.add(step)
                    queue.append(step)
        return seen


def groups(cells, near):
    left = set(cells)
    while left:
        first = left.pop()
        found, queue = [first], [first]
        while queue:
            for each in near(queue.pop()):
                if each in left:
                    left.remove(each)
                    found.append(each)
                    queue.append(each)
        yield found


def outside(design, top):
    """Empty cells that the open air reaches."""
    size, blocks = design.size, design.blocks
    solid = {at for at, block in blocks.items() if not NOT_FULL.search(split(block)[0])}
    seen = {(x, top + 1, z) for x in range(size) for z in range(size)}
    queue = collections.deque(seen)
    while queue:
        x, y, z = queue.popleft()
        for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y - 1, z)):
            if at not in seen and at not in solid and 0 <= at[0] < size and 0 <= at[2] < size and at[1] >= 1:
                seen.add(at)
                queue.append(at)
    return seen


def check(design):
    """Prints a report and returns the number of mistakes that must be fixed."""
    blocks, size, errors = design.blocks, design.size, 0
    highest = HIGHEST[design.world]
    if not blocks:
        print("ERROR: nothing was drawn")
        return 1
    off = [at for at in blocks if not (0 <= at[0] < size and 0 <= at[2] < size and DEEPEST <= at[1] <= highest)]
    if off:
        errors += 1
        print(f"ERROR: {len(off)} blocks are off the plot (x and z run from 0 to {size - 1}, y from {DEEPEST} to {highest}), such as {sorted(off)[:4]}")
    where = collections.defaultdict(list)
    for at, block in blocks.items():
        where[block].append(at)
    for block, places in sorted(where.items()):
        wrong = problem(block)
        if wrong:
            errors += 1
            print(f"ERROR: '{block}' {wrong} ({len(places)} times, first at {min(places)})")
    if errors:
        return errors

    for block, places in sorted(where.items()):
        name = split(block)[0]
        if FALLS.search(name):
            loose = [(x, y, z) for x, y, z in places if y > 0 and (x, y - 1, z) not in blocks and y > 1]
            if loose:
                print(f"WARNING: {len(loose)} {name} would fall, such as {loose[0]}")
        if design.world not in ("nether", "outpost") and GLOWS.search(name) and "lit=false" not in block:
            print(f"NOTE: {len(places)} {name} still glow in the dead city; use redstone_lamp for lights that went out")
        if name == "iron_door" and "open=true" not in block:
            print(f"WARNING: closed iron_door at {places[0]} cannot be opened by hand")

    top = max(y for _, y, _ in blocks)

    def around(at):
        return ((at[0] + a, at[1] + b, at[2] + c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c)

    for floating in groups([at for at in blocks if blocks[at] != "air"], around):
        if min(y for _, y, _ in floating) > 1 and not (design.type == "ceiling" and max(y for _, y, _ in floating) == top):
            print(f"WARNING: {len(floating)} blocks float, around {min(floating)}: {blocks[min(floating)]}")

    if design.type == "ceiling":
        print(f"{len(where)} different blocks, {top + 1} layers high; layer {top} touches the rock")
        return 0
    walker = Walker(design)
    front = [(x, feet, size - 1) for x in range(max(0, design.entrance - 2), min(size, design.entrance + 3)) for feet in (2, 3, 1) if walker.stands(x, feet, size - 1)]
    if not front:
        print(f"ERROR: nobody can step onto the plot at the entrance, x {design.entrance - 2} to {design.entrance + 2} on z {size - 1}")
        return 1
    reached = walker.walk(front)
    columns = collections.defaultdict(list)
    for x, y, z in blocks:
        columns[x, z].append(y)
    floors = []
    for (x, z), layers in columns.items():
        roof = max(layers)
        for y in sorted(set(layers) | {0}):
            height = walker.height(walker.at(x, y, z))
            feet = y * 2 + height
            if 0 < height < 3 and roof * 2 >= feet + 4 and walker.stands(x, feet, z):
                floors.append((x, feet, z))
    indoors = set(floors)
    missed = [found for found in groups(indoors - reached, lambda at: walker.steps(*at)) if len(found) >= 8]
    # Sills, ledges and the tops of furniture come in small groups, which do not count
    inside = len(indoors & reached)
    share = inside / max(1, inside + sum(map(len, missed)))
    print(f"Walking in from the entrance reaches {share:.0%} of {inside + sum(map(len, missed))} covered places to stand" + ("" if share > 0.85 or design.monument else "  <-- too little"))
    for found in sorted(missed, key=len, reverse=True)[:8]:
        xs, ys, zs = zip(*found)
        print(f"  not reached: {len(found)} places, x {min(xs)}-{max(xs)}, z {min(zs)}-{max(zs)}, standing on layer {min(ys) / 2 - 1:g}" + (f" to {max(ys) / 2 - 1:g}" if max(ys) > min(ys) else ""))

    air = outside(design, top)
    seen = collections.Counter()
    fixed = collections.Counter()
    for (x, y, z), block in blocks.items():
        if y > 0 and any(at in air for at in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z))):
            name = split(block)[0]
            if name in ROLES:
                seen["role"] += 1
            elif "glass" not in name and not NOT_FULL.search(name):
                seen["fixed"] += 1
                fixed[name] += 1
    share = seen["fixed"] / max(1, seen["fixed"] + seen["role"])
    print(f"{1 - share:.0%} of the outside is made of roles" + (f"  <-- mostly fixed blocks ({', '.join(f'{n} {c}' for n, c in fixed.most_common(4))}), so it will not match its city" if 1 - share < ROLE_SHARE[design.world] else ""))
    chests = sum(1 for block in blocks.values() if block.startswith("loot:"))
    alive = collections.Counter(block[5:].removesuffix(":none") for block in blocks.values() if block.startswith("life:"))
    if alive:
        beds = sum(1 for block in blocks.values() if "_bed[" in block and "part=head" in block)
        print(f"Lives here: {dict(alive)}, with {beds} beds")
    print(f"{chests} chests, {len(where)} different blocks, highest layer {top}")
    return 0
