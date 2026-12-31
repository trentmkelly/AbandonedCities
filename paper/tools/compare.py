# /// script
# requires-python = ">=3.10"
# dependencies = ["nbtlib==2.0.4"]
# ///
"""Compare saved 26.4.1 sections, including air, without loading or editing either world."""
import argparse
import gzip
import io
import json
import zlib
from collections import Counter
from pathlib import Path

import nbtlib

# Seed 1, default options. A square of five chunks on a side around each point.
SITES = [
    ("overworld", 1126, 1435),
    ("overworld", -7808, 12032),
    ("overworld", -1562, -10206),
    ("the_nether", -986, 644),
    ("the_end", -4624, -2640),
    ("overworld", -386, -958),
    ("overworld", 2651, 704),
    ("overworld", -3176, 699),
    ("the_end", -4536, -2670),
]


def dimension(world, name):
    root = world / "dimensions/minecraft" / name
    settings = Path("data/minecraft/world_gen_settings.dat")
    path = root / settings if (root / settings).exists() else world / settings
    if nbtlib.load(path)["data"]["seed"] != 1:
        raise ValueError(f"Expected seed 1 for {root}")
    return root


def chunk(root, x, z):
    file = root / "region" / f"r.{x // 32}.{z // 32}.mca"
    with file.open("rb") as region:
        region.seek(4 * (x % 32 + 32 * (z % 32)))
        sector = int.from_bytes(region.read(3), "big")
        if not sector:
            raise ValueError(f"Missing chunk {x}, {z} in {file}")
        region.seek(4096 * sector)
        size = int.from_bytes(region.read(4), "big")
        decompress = {1: gzip.decompress, 2: zlib.decompress, 3: bytes}[region.read(1)[0]]
        data = nbtlib.File.parse(io.BytesIO(decompress(region.read(size - 1))))
    if data["status"] != "minecraft:full" or (data["xPos"], data["zPos"]) != (x, z):
        raise ValueError(f"Not a fully generated chunk at {x}, {z} in {file}")
    return data


def state(entry):
    # Mixed NBT lists wrap bare strings in single-key compounds.
    if isinstance(entry, str):
        return str(entry)
    if "" in entry:
        return str(entry[""])
    props = ",".join(f"{k}={v}" for k, v in sorted(entry.get("properties", {}).items()))
    return str(entry["id"]) + (f"[{props}]" if props else "")


def unpack(section, field):
    box = section[field]
    palette = [state(item) for item in box["palette"]]
    count, minimum = (4096, 4) if field == "block_states" else (64, 1)
    if len(palette) == 1:
        return palette * count
    bits = max(minimum, (len(palette) - 1).bit_length())
    mask = (1 << bits) - 1
    per_long = 64 // bits
    words = list(map(int, box["data"]))
    return [palette[(words[i // per_long] >> (bits * (i % per_long))) & mask] for i in range(count)]


def loot(chunk_data):
    return {(e["x"], e["y"], e["z"]): (e["id"], e["LootTable"], e.get("LootTableSeed"))
            for e in chunk_data["block_entities"] if "LootTable" in e}


AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}


def compare(worlds, name, x, z):
    roots = [dimension(world, name) for world in worlds]
    changes = Counter()
    blocks = solid = biomes = loot_errors = containers = city_errors = 0
    for cx in range(x // 16 - 2, x // 16 + 3):
        for cz in range(z // 16 - 2, z // 16 + 3):
            chunks = [chunk(root, cx, cz) for root in roots]
            left, right = map(loot, chunks)
            for key in left.keys() | right.keys():
                a, b = left.get(key), right.get(key)
                if any(v and v[1].startswith("abandonedcities:") for v in (a, b)):
                    containers += 1
                    city_errors += a != b
                else:
                    loot_errors += a != b
            a, b = [{s["Y"]: s for s in c["sections"] if "block_states" in s} for c in chunks]
            if not a or a.keys() != b.keys():
                raise ValueError(f"Different section bounds at {cx}, {cz}")
            for y in a:
                blocks += 4096
                for field in ("block_states", "biomes"):
                    old, new = unpack(a[y], field), unpack(b[y], field)
                    if field == "block_states":
                        solid += sum(s not in AIR for s in old)
                    if old == new:
                        continue
                    if field == "biomes":
                        biomes += sum(i != j for i, j in zip(old, new))
                    else:
                        changes.update((i, j) for i, j in zip(old, new) if i != j)
    occupied = sum(n for (old, new), n in changes.items() if old not in AIR or new not in AIR)
    solid += sum(n for (old, new), n in changes.items() if old in AIR and new not in AIR)
    print(f"{name} {x}, {z}    {changes.total():,}/{blocks:,} states differ, "
          f"{biomes:,} biome cells differ, {city_errors}/{containers} city loot differences, "
          f"{loot_errors} other loot differences")
    for (old, new), n in changes.most_common(4):
        print(f"  {n:5}  {old} -> {new}")
    return changes.total(), blocks, occupied, solid, city_errors, containers, biomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("worlds", nargs="*", type=Path)
    parser.add_argument("--commands", action="store_true", help="print console commands for both test servers")
    args = parser.parse_args()
    if args.commands:
        print("gamerule random_tick_speed 0")
        for name, x, z in SITES:
            print(f"execute in minecraft:{name} run forceload add {x-32} {z-32} {x+32} {z+32}")
        print("save-all flush")
        return
    if len(args.worlds) != 2:
        parser.error("provide two world folders or --commands")
    a, b = [json.loads((world / "abandonedcities.json").read_text()) for world in args.worlds]
    if a != b:
        parser.error("world generation settings differ")
    results = [compare(args.worlds, *site) for site in SITES]
    changed, total, occupied, solid, city_errors, containers, biomes = map(sum, zip(*results))
    print(f"Matching block states including air: {total-changed:,}/{total:,} ({1-changed/total:.4%})")
    print(f"Matching states where either world has a non-air block: {solid-occupied:,}/{solid:,} ({1-occupied/solid:.4%})")
    print(f"Matching city loot locations, tables and seeds: {containers-city_errors}/{containers}")
    print(f"Biome cell differences: {biomes}")


if __name__ == "__main__":
    main()
