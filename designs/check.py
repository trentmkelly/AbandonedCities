"""Looks for mistakes in a design: blocks that do not exist, things that float, rooms nobody can walk into."""
import collections
import functools
import glob
import json
import os
import re
import zipfile

from kit import DEEP_LOOT, END_LOOT, HIDDEN_LOOT, HOLDS_WATER, JOBS, LIFE, LOOT, NOT_FULL, ROLES, SIDES, UNSEEN, WALKED, neighbours, split

DEEPEST = {"deep": -12, "hidden": -16, "end": -24, "site": -48}
# The Nether has a roof
HIGHEST = {"overworld": 110, "town": 60, "outpost": 24, "nether": 62, "deep": 44, "hidden": 36, "end": 64, "site": 125}
# Share of the outside that should be made of roles
ROLE_SHARE = {"overworld": 0.7, "town": 0.6, "outpost": 0.5, "nether": 0.7, "deep": 0.4, "hidden": 0.55, "end": 0.6, "site": 0.4}
PASSABLE = re.compile(r"^(air|water|cobweb|bush|fern|large_fern|leaf_litter|redstone_wire|tripwire_hook|lever|sugar_cane|bamboo|moss_carpet|end_rod|pointed_dripstone"
                      r"|dandelion|poppy|cornflower|azure_bluet|oxeye_daisy|allium|lily_of_the_valley|lilac|peony|wildflowers|sea_pickle|scaffolding|tripwire|hanging_roots|glow_lichen|flower_pot|dead_bush)$"
                      r"|_carpet$|_door$|_fence_gate$|_button$|_plate$|_sign$|_banner$|torch$|rail$|^ladder|vine$|_grass$|_bush$|_sapling$|_tulip$|_mushroom$|_coral$|_coral_fan$|_shelf$|_rod$|_petals$|^life:")
# What flowing water carries away
WASHES = re.compile(r"torch$|_carpet$|_button$|_plate$|^lever$|^flower_pot$|^potted_|^redstone|^repeater$|^comparator$|_sapling$|_tulip$|_mushroom$|^cobweb$|^fern$|_petals$|^snow$|^tripwire|^cake$|_bush$|_head$|_skull$|^leaf_litter$"
                    r"|^(dandelion|poppy|cornflower|azure_bluet|oxeye_daisy|allium|lily_of_the_valley|wildflowers)$")
PRECIOUS = re.compile(r"^(diamond|netherite|emerald|lapis|iron)_block$|^(beacon|conduit)$")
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
        return None if name[5:] in LOOT + ["deep/" + table for table in DEEP_LOOT] + ["hidden/" + table for table in HIDDEN_LOOT] + ["end/" + table for table in END_LOOT] and state.get("facing") in SIDES else "is not a chest we know"
    if name.startswith("life:"):
        _, kind, job = name.split(":")
        return None if kind in LIFE and job in JOBS else "is nobody we know"
    if name.startswith("socket:"):
        return None if name[7:] in "0123456" else "is not one of the seven sockets"
    if name in ("air", "water"):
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


def brink(design):
    """The first row of a plot in the End that has land under it. Houses on a rim and docks reach out over nothing."""
    return {"rim": design.size // 2, "dock": design.size - 5}.get(design.type, 0) if design.world == "end" else 0


class Walker:
    """Moves like a player, on whole and half blocks. Feet are measured in halves."""

    def __init__(self, design):
        self.blocks, self.size = design.blocks, design.size
        # Huts on a bridge have nothing but water under them
        self.ground = "air" if design.type.endswith("_hut") or design.world == "end" and design.type == "hanging" else "grass"
        # North of this line there is no land either
        self.edge = brink(design)
        self.cliff, self.sea, self.swims = design.cliff, design.sea, design.world == "site"
        # The bed of the sea
        self.bed = min(0, min((y for _, y, _ in design.blocks), default=0)) - 2
        self.names = {block: split(block)[0] for block in set(design.blocks.values())}

    def at(self, x, y, z):
        block = self.blocks.get((x, y, z))
        if block is not None:
            return block
        if z < self.sea:
            return "air" if y > 0 else "water" if y > self.bed else self.ground
        if self.cliff and z < self.cliff[0]:
            return self.ground if y <= -self.cliff[1] else "air"
        return self.ground if y <= 0 and z >= self.edge else "air"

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
        name = split(self.at(x, y, z))[0]
        return bool(CLIMBABLE.search(name)) or self.swims and name == "water"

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
    off = [at for at in blocks if not (0 <= at[0] < size and 0 <= at[2] < size and DEEPEST.get(design.world, -6) <= at[1] <= highest)]
    if off:
        errors += 1
        print(f"ERROR: {len(off)} blocks are off the plot (x and z run from 0 to {size - 1}, y from {DEEPEST.get(design.world, -6)} to {highest}), such as {sorted(off)[:4]}")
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
        if design.world not in ("nether", "outpost", "deep", "hidden", "end") and GLOWS.search(name) and "lit=false" not in block:
            print(f"NOTE: {len(places)} {name} still glow in the dead city; use redstone_lamp for lights that went out")
        if name == "iron_door" and "open=true" not in block:
            print(f"WARNING: closed iron_door at {places[0]} cannot be opened by hand")

    top = max(y for _, y, _ in blocks)

    def around(at):
        return ((at[0] + a, at[1] + b, at[2] + c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c)

    for floating in groups([at for at in blocks if blocks[at] not in ("air", "water") and not blocks[at].startswith("life:")], around):
        if min(y for _, y, _ in floating) > 1 and not (design.type in ("ceiling", "hanging") and max(y for _, y, _ in floating) == top):
            print(f"WARNING: {len(floating)} blocks float, around {min(floating)}: {blocks[min(floating)]}")

    if design.world == "deep":
        errors = check_water(design, where)
        if errors:
            return errors
        report(design, where, top)
        return 0
    if design.type == "ceiling":
        print(f"{len(where)} different blocks, {top + 1} layers high; layer {top} touches the rock")
        return 0
    if design.sea:
        leaks = [at for at in where["air"] if any(design.is_wet(beside) for beside in neighbours(at)[:5])]
        if leaks:
            print(f"ERROR: the sea would flow into {len(leaks)} places with air, such as {leaks[:4]}. Seal dry rooms below the surface with full blocks, glass or doors")
            return 1
    walker = Walker(design)
    middle = size // 2
    front = [(middle, 2, middle + 2)] if design.world == "end" and design.type == "hanging" else [(x, feet, size - 1) for x in range(max(0, design.entrance - 2), min(size, design.entrance + 3)) for feet in (2, 3, 1) if walker.stands(x, feet, size - 1)]
    arrivals = [each for each in design.marks if each["kind"] == "arrival"]
    if arrivals:
        front = [(each["x"], each["y"] * 2 + half, each["z"]) for each in arrivals for half in (0, 1, -1) if walker.stands(each["x"], each["y"] * 2 + half, each["z"])]
        if not front:
            print(f"ERROR: nobody can stand where people arrive, {[(each['x'], each['y'], each['z']) for each in arrivals]}")
            return 1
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

    far = [each for each in design.marks if each["kind"] in WALKED and not any((each["x"] + a, each["y"] * 2 + b, each["z"] + c) in reached for a in (-2, -1, 0, 1, 2) for b in range(-3, 4) for c in (-2, -1, 0, 1, 2))]
    for each in far:
        print(f"WARNING: nobody can walk to the {each['kind']} marked at {each['x']}, {each['y']}, {each['z']}")
    if design.world == "site":
        kinds = collections.Counter(each["kind"] for each in design.marks)
        shut = [at for at, block in blocks.items() if block.startswith("loot:") and not any((at[0] + a, at[1] * 2 + b, at[2] + c) in reached for a in range(-3, 4) for b in range(-4, 4) for c in range(-3, 4))]
        print(f"Marks: {dict(kinds)}" + (f"  WARNING: chests out of reach: {shut}" if shut else ""))
    report(design, where, top)
    return 0


def check_water(design, where):
    """The rules of the sunken city: air stays in, nothing washes away, and a swimmer can get everywhere."""
    blocks, size, errors = design.blocks, design.size, 0
    leaks = [at for at in where["air"] if any(design.is_wet(beside) for beside in neighbours(at)[:5])]
    if leaks:
        errors += 1
        print(f"ERROR: water would flow into {len(leaks)} places with air, such as {leaks[:4]}. Seal the sides and the top of a dry room with full blocks, glass or doors")
    washed = [at for at, block in blocks.items() if WASHES.search(split(block)[0]) and any(design.is_wet(beside) for beside in neighbours(at))]
    if washed:
        errors += 1
        print(f"ERROR: water would wash away {len(washed)} things, such as " + ", ".join(f"{split(blocks[at])[0]} at {at}" for at in washed[:4]))
    lit = [at for at, block in blocks.items() if re.search(r"candle$|campfire$", split(block)[0]) and "lit=true" in block and "waterlogged=true" in block]
    if lit:
        errors += 1
        print(f"ERROR: {len(lit)} flames burn under water, such as at {lit[0]}")
    if errors:
        return errors
    rich = {name: len(places) for name, places in where.items() if PRECIOUS.search(split(name)[0]) or name == "gold_block" and len(places) > 12}
    if rich:
        print(f"NOTE: players will mine these: {rich}")

    walker = Walker(design)
    top = max(y for _, y, _ in blocks)
    low = min(0, min(y for _, y, _ in blocks))
    inside = lambda x, y, z: -1 <= x <= size and -1 <= z <= size and low <= y <= top + 1

    def open_at(at):
        block = blocks.get(at)
        return at[1] > 0 or not (0 <= at[0] < size and 0 <= at[2] < size) and at[1] > 0 if block is None else walker.height(block) == 0

    @functools.lru_cache(None)
    def carried(at):
        """True if a player can stay at this height: in water, on a ladder or on something."""
        below = (at[0], at[1] - 1, at[2])
        return design.is_wet(at) or design.is_wet(below) or not open_at(below) or walker.climbs(*at)

    seen = {(-1, top + 1, -1)}
    queue = collections.deque(seen)
    while queue:
        at = queue.popleft()
        x, y, z = at
        steps = [(x, y - 1, z)]
        if carried(at):
            steps += [(x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z)]
        elif carried((x, y - 1, z)):
            # The top of a jump
            steps += [(x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1)]
        for to in steps:
            if to not in seen and inside(*to) and open_at(to):
                seen.add(to)
                queue.append(to)
    roofs = collections.defaultdict(lambda: -99)
    for (x, y, z), block in blocks.items():
        if walker.height(block):
            roofs[x, z] = max(roofs[x, z], y)
    covered = {(x, y, z) for (x, z), roof in roofs.items() for y in range(low, roof) if open_at((x, y, z))}
    missed = [found for found in groups(covered - seen, neighbours) if len(found) >= 12]
    total = len(covered & seen) + sum(map(len, missed))
    share = len(covered & seen) / max(1, total)
    print(f"Swimming in reaches {share:.0%} of {total} covered places" + ("" if share > 0.85 else "  <-- too little"))
    for found in sorted(missed, key=len, reverse=True)[:8]:
        xs, ys, zs = zip(*found)
        print(f"  not reached: {len(found)} places, x {min(xs)}-{max(xs)}, y {min(ys)}-{max(ys)}, z {min(zs)}-{max(zs)}")
    shut = [at for at, block in blocks.items() if block.startswith("loot:") and not any(beside in seen for beside in neighbours(at))]
    if shut:
        print(f"WARNING: nobody can get to the chests at {shut}")
    stuck = [at for at, block in blocks.items() if re.match("life:(elder_)?guardian", block) and any(not open_at(beside) for beside in neighbours(at))]
    if stuck:
        print(f"WARNING: the guardians at {stuck} need open water on every side")
    dry = len(where["air"])
    print(f"{dry} places hold air" if dry else "No air in here")
    return 0


def report(design, where, top):
    """What the outside is made of, who lives here and what there is to find."""
    blocks = design.blocks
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
