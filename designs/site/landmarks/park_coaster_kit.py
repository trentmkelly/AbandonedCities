"""The track of the roller coaster: a pen that draws it, a checker that proves it, and a cart that rides it. Draws nothing by itself."""
import math

from kit import ORDER, SIDES, opposite, split, family

MOVE = SIDES
PLAIN, POWER, BRAKE, SENSOR = "plain", "power", "brake", "sensor"
FLAT_GAP = 10         # a cart on the flat never has to go further than this without a push


class Cell:
    def __init__(self, x, y, z):
        self.x, self.y, self.z, self.kind, self.tag = x, y, z, None, ""

    @property
    def at(self):
        return self.x, self.y, self.z


class Track:
    """Walks over the land and leaves a rail in every cell. All lengths are in cells."""

    def __init__(self, x, y, z, facing):
        self.cells = [Cell(x, y, z)]
        self.facing = facing
        self.tag = ""

    def step(self, facing, dy=0):
        last = self.cells[-1]
        dx, dz = MOVE[facing]
        self.cells.append(Cell(last.x + dx, last.y + dy, last.z + dz))
        self.cells[-1].tag = self.tag
        self.facing = facing
        return self

    def flat(self, n=1):
        for _ in range(n):
            self.step(self.facing)
        return self

    def up(self, n):
        for _ in range(n):
            self.step(self.facing, 1)
        return self

    def down(self, n):
        for _ in range(n):
            self.step(self.facing, -1)
        return self

    def diag(self, to, n=1):
        """`n` cells on and `n` cells towards `to`, by turns, which rides like a slanting line. Goes on towards `to`."""
        first = self.facing
        for _ in range(n):
            self.step(first)
            self.step(to)
        return self

    def slope(self, n, fall):
        """`n` cells on, the first `fall` of them going down."""
        return self.down(fall).flat(n - fall)

    def kind(self, kind, back=0):
        self.cells[-1 - back].kind = kind
        return self

    def close(self):
        """The last cell must be the first one again."""
        assert self.cells[-1].at == self.cells[0].at, f"The loop ends at {self.cells[-1].at} and not at {self.cells[0].at}"
        self.cells[0].tag = self.cells[-1].tag
        self.cells.pop()
        return self

    # ---- What follows from the cells

    def around(self, i):
        n = len(self.cells)
        return self.cells[i - 1], self.cells[i], self.cells[(i + 1) % n]

    def sides(self, i):
        """The sides of the cell on which the track comes in and goes out."""
        a, b, c = self.around(i)
        name = {move: side for side, move in MOVE.items()}
        return name[a.x - b.x, a.z - b.z], name[c.x - b.x, c.z - b.z]

    def shape(self, i):
        a, b, c = self.around(i)
        back, on = self.sides(i)
        if c.y > b.y:
            return "ascending_" + on
        if a.y > b.y:
            return "ascending_" + back
        pair = {back, on}
        return next(s for s in ("north_south", "east_west", "north_east", "north_west", "south_east", "south_west") if set(s.split("_")) == pair)

    def curve(self, i):
        back, on = self.sides(i)
        return on != opposite(back)

    def climbs(self, i):
        a, b, c = self.around(i)
        return c.y > b.y

    def falls(self, i):
        a, b, c = self.around(i)
        return a.y > b.y

    def power(self, flat=7):
        """Chooses where the cart is pushed: on every second block uphill, twice before a long bend, and now and then on the flat."""
        since = pushed = 99
        n = len(self.cells)
        for i, cell in enumerate(self.cells):
            since, pushed = since + 1, pushed + 1
            if cell.kind in (BRAKE, SENSOR):
                since = 0 if cell.kind == BRAKE else since
                continue
            if cell.kind == POWER:
                since = pushed = 0
                continue
            cell.kind = PLAIN
            if self.curve(i):
                continue
            if self.falls(i):
                since = 0 if self.falls(i - 1) else since
                continue
            soon = next((k for k in range(1, 14) if not self.curve((i + k) % n)), 14)     # a long bend ahead: push before it
            want = 2 if self.climbs(i) else flat
            later = next((k for k in range(1, 14) if not self.curve((i + 1 + k) % n)), 14)
            if (pushed if self.climbs(i) else since) >= want or (soon > 5 or later > 5 and not self.curve((i + 1) % n)) and not self.climbs(i):
                cell.kind = POWER
                since = pushed = 0

    def block(self, i):
        kind, shape = self.cells[i].kind, self.shape(i)
        if kind == PLAIN:
            return f"rail[shape={shape}]"
        if kind == SENSOR:
            return f"detector_rail[powered=false,shape={shape}]"
        return f"powered_rail[powered={'true' if kind == POWER else 'false'},shape={shape}]"


# ---------------------------------------------------------------- the proof

def ends(shape):
    """Where a rail leads: side -> by how many layers higher the track goes on there."""
    if shape.startswith("ascending_"):
        side = shape[10:]
        return {side: 1, opposite(side): 0}
    return {side: 0 for side in shape.split("_")}


def prove(d, start, solid_extra=()):
    """Walks the loop in the finished design, looking at nothing but its blocks. Stops the script if anything is wrong."""
    wrong = []
    rails = {at: split(b) for at, b in d.blocks.items() if split(b)[0].endswith("rail")}

    def rigid(at):
        b = d.get(*at)
        if b is None:
            return at[1] <= 0
        name, state = split(b)
        return family(name) == "full" and name not in ("air", "water") or state.get("type") in ("top", "double")

    def follow(at, side):
        """The rail that lies beyond this side of a rail."""
        dx, dz = MOVE[side]
        rise = ends(rails[at][1]["shape"])[side]
        for y in (at[1] + rise, at[1] + rise - 1):
            to = (at[0] + dx, y, at[2] + dz)
            if to in rails:
                reach = ends(rails[to][1]["shape"])
                back = opposite(side)
                if back in reach and y + reach[back] == at[1] + rise:
                    return to, next(s for s in reach if s != back)
        return None, None

    path, at, side = [], start, None
    first = ends(rails[start][1]["shape"])
    side = "west" if "west" in first else next(iter(first))
    while True:
        path.append(at)
        to, out = follow(at, side)
        if to is None:
            wrong.append(f"the track ends at {at} towards {side}")
            break
        at, side = to, out
        if at == start:
            break
        if len(path) > 5000:
            wrong.append("the track never comes back")
            break
    on = {at: rails[at][0] == "powered_rail" and rails[at][1].get("powered") == "true" for at in path}
    for n, (x, y, z) in enumerate(path):
        name, state = rails[x, y, z]
        below = d.get(x, y - 1, z)
        slope = state["shape"].startswith("ascending_")
        if not rigid((x, y - 1, z)):
            wrong.append(f"nothing carries the rail at {x, y, z}: {below}")
        if slope and not rigid((x + MOVE[state['shape'][10:]][0], y, z + MOVE[state['shape'][10:]][1])):
            wrong.append(f"the slope at {x, y, z} leans on nothing")
        for up in range(1, 4 if slope else 3):
            if d.get(x, y + up, z) not in (None, "air") or d.get(x, y + up, z) is None and y + up <= 0:       # undrawn down there is earth
                wrong.append(f"no room over the rail at {x, y, z}: {d.get(x, y + up, z)}")
        if "_" in state["shape"] and not slope and state["shape"] not in ("north_south", "east_west"):      # a cart cuts the corner a little
            a, b = (MOVE[side] for side in state["shape"].split("_"))
            for up in (0, 1):
                corner = (x + a[0] + b[0], y + up, z + a[1] + b[1])
                if family(split(d.get(*corner) or "air")[0]) == "full":
                    wrong.append(f"the bend at {x, y, z} is too narrow: {d.get(*corner)}")
        touching = [(x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z)]
        source = any(d.get(*t) == "redstone_block" for t in touching)
        if name == "powered_rail" and "_" in state["shape"] and state["shape"] in ("north_east", "north_west", "south_east", "south_west"):
            wrong.append(f"powered curve at {x, y, z}")
        if on[x, y, z] and below != "redstone_block":
            wrong.append(f"no redstone block under {x, y, z}")
        if name == "powered_rail" and not on[x, y, z]:
            if source:
                wrong.append(f"the brake at {x, y, z} would be powered")
            if on.get(path[n - 1]) or on.get(path[(n + 1) % len(path)]):
                wrong.append(f"the brake at {x, y, z} touches a rail that is on")
        # Other tracks: five layers from rail to rail, or well apart
        for other in ((x + a, y + b, z + c) for a in (-1, 0, 1) for c in (-1, 0, 1) for b in range(-4, 5)):
            if other in on:
                apart = abs(path.index(other) - n) if other in rails else 99
                if min(apart, len(path) - apart) > 9:
                    wrong.append(f"{x, y, z} and {other} are too close to each other")
    # A push in time
    def push(n):
        return on[path[n % len(path)]]
    gap, worst = 0, (0, None)
    for n in range(2 * len(path)):
        here, before, after = path[n % len(path)], path[n % len(path) - 1], path[(n + 1) % len(path)]
        brake = rails[here][0] == "powered_rail" and not on[here]
        bend = not rails[here][1]['shape'].startswith('ascending_') and rails[here][1]['shape'] not in ('north_south', 'east_west')
        gap = 0 if push(n) or brake or here[1] < before[1] else gap + (0.71 if bend else 1)
        if gap > worst[0]:
            worst = gap, here
        if after[1] > here[1] and not (push(n) or push(n - 1) or push(n - 2)):
            wrong.append(f"no push uphill at {here}")
    if worst[0] > FLAT_GAP:
        wrong.append(f"{worst[0]:.1f} blocks without a push before {worst[1]}")
    stray = set(rails) - set(path)
    for each in sorted(set(wrong))[:30]:
        print("TRACK:", each)
    if wrong:
        raise SystemExit(f"The track has {len(wrong)} mistakes")
    highest, lowest = max(y for _, y, _ in path), min(y for _, y, _ in path)
    print(f"Track proven: a loop of {len(path)} rails, {sum(on.values())} of them push, layers {lowest} to {highest}, longest way without a push or a fall {worst[0]:.1f} blocks; {len(stray)} rails lie elsewhere")
    return path, rails, on


def ride(path, rails, on, start, rider=True, pause=56, press=30, place=0.5, log=None):
    """Rides once around with the arithmetic of the game's own minecarts (OldMinecartBehavior). `start` is the cell where the cart waits. Returns ticks."""
    n = len(path)
    cells = []
    for i, at in enumerate(path):
        name, state = rails[at]
        shape = state["shape"]
        before, after = path[i - 1], path[(i + 1) % n]
        bend = shape in ("north_east", "north_west", "south_east", "south_west")
        slope = 0
        if shape.startswith("ascending_"):
            dx, dz = MOVE[shape[10:]]
            slope = 1 if (at[0] + dx, at[2] + dz) == (after[0], after[2]) else -1
        cells.append((name, bend, slope))
    i, s, v, tick, stop = path.index(start), place, 0.0, 0, 0
    low = {}
    held = press          # how long the button still powers the brake he stands on
    went = most = 0

    def level(i, s):
        slope = cells[i][2]
        return path[i][1] + (s if slope > 0 else 1 - s if slope < 0 else 0)

    while tick < 20000:
        tick += 1
        name, bend, slope = cells[i]
        live = on[path[i]] or name == "powered_rail" and held > 0
        brake = name == "powered_rail" and not live
        held -= 1
        v -= 0.0078125 * slope
        v = max(-2.0, min(2.0, v))
        if brake:
            v = 0.0 if abs(v) < 0.03 else v * 0.5
            if v == 0.0:
                stop += 1
                if i == path.index(start) or went > n - 4:
                    return tick, low, path[i]
                if stop > pause:
                    held, stop = 25, 0
        reach = 0.566 if bend else 0.4              # the limit holds for each direction by itself
        go = max(-reach, min(reach, v * (0.75 if rider else 1.0)))
        before = level(i, s)
        s += go / (0.707 if bend else 1.0)
        if s >= 1:
            over = (s - 1) * (0.707 if bend else 1.0)
            i, went = (i + 1) % n, went + 1
            s = over / (0.707 if cells[i][1] else 1.0)
        elif s < 0:
            i, went, s = (i - 1) % n, went - 1, 1 + s
            if went < -3 or went < most - 6:
                return None, low, path[i]
        most = max(most, went)
        fell = before - level(i, s)
        v *= 0.997 if rider else 0.96
        if v:
            v = max(0.0, abs(v) + 0.05 * fell) * (1 if v > 0 else -1)
        if live and abs(v) > 0.01:
            v += math.copysign(0.06, v)
        low[i] = min(low.get(i, 9), v)
        if log is not None:
            log.append((tick, path[i], round(v, 3)))
    return None, low, path[i]


# ---------------------------------------------------------------- holding a cart and letting it go by itself

def timer(d, track, i, out, floor="wood_beam[axis=y]", corner="wood_beam[axis=y]"):
    """A cart that rolls over the detector in cell `i` frees the brake two cells on, 2.8 seconds later: the detector powers the block below it, and
    from there seven repeaters run out to the side `out`, along the track and back again. They lie one layer below the detector."""
    c = track.cells[i]
    ahead = track.sides(i)[1]
    (ox, oz), (fx, fz) = SIDES[out], SIDES[ahead]
    y = c.y - 1
    chain = [(1, 0, opposite(out)), (2, 0, opposite(out)), (3, 0, opposite(out)), (4, 0, None), (4, 1, opposite(ahead)), (4, 2, None), (3, 2, out), (2, 2, out), (1, 2, out)]
    for k, f, source in chain:
        x, z = c.x + ox * k + fx * f, c.z + oz * k + fz * f
        d.clear(x, y, z, x, y + 2, z)
        d.set(x, y - 1, z, floor)
        d.set(x, y, z, corner if source is None else f"repeater[facing={source},delay=4,locked=false,powered=false]")
    return c.at, (c.x + fx * 2, y, c.z + fz * 2)


def prove_timer(d, sensor, brake):
    """Follows the pulse through the finished design and returns how many ticks of the game it takes."""
    at, ticks, seen = (sensor[0], sensor[1] - 1, sensor[2]), 0, set()
    while True:
        seen.add(at)
        for side, (dx, dz) in SIDES.items():
            to = (at[0] + dx, at[1], at[2] + dz)
            name, state = split(d.get(*to) or "air")
            if name == "repeater" and state["facing"] == opposite(side) and to not in seen:
                while name == "repeater":
                    assert family(split(d.get(to[0], to[1] - 1, to[2]) or "air")[0]) == "full", f"nothing under the repeater at {to}"
                    seen.add(to)
                    ticks += 2 * int(state["delay"])
                    to = (to[0] + dx, to[1], to[2] + dz)
                    name, state = split(d.get(*to) or "air")
                    if name == "repeater" and state["facing"] != opposite(side):
                        raise SystemExit(f"TIMER: the repeater at {to} looks the wrong way")
                if to == brake:
                    assert name == "powered_rail" and state["powered"] == "false"
                    return ticks
                if family(name) != "full":
                    raise SystemExit(f"TIMER: the pulse ends at {to}, in {name}")
                at = to
                break
        else:
            raise SystemExit(f"TIMER: the pulse ends at {at}")


def prove_dry(d):
    """No water may find a way out of its bed."""
    leaks = [at for at, block in d.blocks.items() if block == "water" and at[1] <= 0
             for to in ((at[0] + 1, at[1], at[2]), (at[0] - 1, at[1], at[2]), (at[0], at[1], at[2] + 1), (at[0], at[1], at[2] - 1), (at[0], at[1] - 1, at[2])) if d.get(*to) == "air"]
    lit = [at for at, block in d.blocks.items() if block == "redstone_lamp"
           for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)) if d.get(at[0] + a, at[1] + b, at[2] + c) == "redstone_block"]
    if leaks or lit:
        raise SystemExit(f"Water runs out at {leaks[:5]}; lamps burn at {lit[:5]}")
