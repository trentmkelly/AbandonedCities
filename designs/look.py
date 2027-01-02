"""Takes pictures of a saved design.

    python3 designs/look.py fire_station                      the outside, from four sides
    python3 designs/look.py fire_station --floors 0 5 10      looking down on the floors that lie on these layers, roof and walls cut away
    python3 designs/look.py fire_station --at 14,2.6,20,180,5   from a point: x, y, z, yaw, pitch (repeat for more; write --at=-8,... if x is negative)
        yaw 0 looks south, 90 west, 180 north, 270 east; positive pitch looks down; eyes are 1.6 above the floor's top
    --city red_brick   one of: sandstone red_sandstone white_plaster mud_brick red_brick pale_limestone dark_stone timber grey_granite concrete
                       and in the Nether: nether_brick blood_brick blackstone basalt bone warped obsidian
                       and in the sunken city: white black red
                       and in the hidden city: tuff clay rose
                       and in the End: pale violet straw dark
    --walls 1          another pair of wall blocks from the same city
    --ending fire      ruined, by one of: flood quarantine fire exodus siege sand freeze overgrown; or intact, with the lights on
    --bare             without the land and the sea around and below, to see shafts, legs and cellars of great sites from outside
    --out FILE         where to put the picture (printed at the end)
"""
import argparse
import fcntl
import glob
import math
import os
import re
import shutil
import subprocess
import sys
import time

from check import client
from kit import ROOT, WORLDS, output

PICTURES = os.path.join(ROOT, "build/designs")


def java(tool):
    homes = [os.environ.get("JAVA_HOME")] + sorted(glob.glob("/usr/lib/jvm/java-25*"))
    return next((os.path.join(home, "bin", tool) for home in homes if home and os.path.exists(os.path.join(home, "bin", tool))), tool)


def gson():
    return glob.glob(os.path.expanduser("~/.gradle/caches/modules-2/files-2.1/com.google.code.gson/gson/2.15.0/*/gson-2.15.0.jar"))[0]


def compile_renderer():
    """Only if something changed, and into a new folder, because others may be using the old one. Returns the folder."""
    sources = [os.path.join(folder, name) for kind in ("main", "preview") for folder, _, names in os.walk(os.path.join(ROOT, "planner/src", kind, "java"))
               for name in names if name.endswith(".java")]
    resources = os.path.join(ROOT, "planner/src/main/resources")
    changed = max(map(os.path.getmtime, sources + glob.glob(os.path.join(resources, "abandonedcities/*/*.json")) + glob.glob(os.path.join(resources, "abandonedcities/*/*/*.json"))))
    os.makedirs(PICTURES, exist_ok=True)
    folder = os.path.join(PICTURES, f"classes-{int(changed)}")
    with open(os.path.join(PICTURES, "compile.lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not os.path.exists(folder):
            for old in glob.glob(os.path.join(PICTURES, "classes-*")):
                if time.time() - os.path.getmtime(old) > 600:
                    shutil.rmtree(old, ignore_errors=True)
            new = folder + ".new"
            shutil.rmtree(new, ignore_errors=True)
            shutil.copytree(resources, new, ignore=shutil.ignore_patterns("designs"))
            subprocess.run([java("javac"), "-nowarn", "-d", new, "-cp", gson(), *sources], check=True)
            os.rename(new, folder)
    return folder


def end_city(head):
    """The stone of the age a building of the End belongs to."""
    return "pale" if "home_first" in head else "dark" if "home_third" in head or '"heart"' in head else "violet"


def views(size, top, low=0):
    """Cameras that see the whole plot from the street, from above and from behind. With `low` they also look from out there where no land is."""
    middle = size / 2
    # Far enough that a ball around the whole building fits into the picture
    distance = 1.3 * math.hypot(size * 0.7, top / 2)
    away, up = distance * 0.57, top * 0.45 + distance * 0.59

    def towards(name, x, y, z, target):
        dx, dy, dz = middle - x, target - y, middle - z
        return f"{name}:{x:.1f},{y:.1f},{z:.1f},{math.degrees(math.atan2(-dx, dz)):.1f},{math.degrees(math.atan2(-dy, math.hypot(dx, dz))):.1f}"

    far = size + max(size * 0.3, top * 0.55) + 2
    if low:
        half = (top + low) / 2
        return [towards("Front, from the south-east and above", middle + away * 0.8, up, middle + away * 1.1, half),
                towards("Back, from the north-west", middle - away, half + distance * 0.2, middle - away, half),
                towards("From a bridge, north", middle + 4, half - distance * 0.1, middle - distance * 0.95, half),
                towards("From below, north-east", middle + away * 0.7, low - distance * 0.45, middle - away * 0.9, half)]
    return [towards("From the street", middle, 3, far, 2 + top * 0.36),
            towards("Front, from the south-east", middle + away, up, middle + away, top * 0.45),
            towards("Back, from the north-west", middle - away, up, middle - away, top * 0.45),
            towards("Street level, from the south-west", -size * 0.06, 2.6, size * 1.14, 2 + top * 0.3)]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("design")
    parser.add_argument("--floors", type=float, nargs="+")
    parser.add_argument("--at", action="append")
    parser.add_argument("--city", help="red_brick, or nether_brick for what belongs in the Nether")
    parser.add_argument("--walls", default="0")
    parser.add_argument("--ending", default="new")
    parser.add_argument("--bare", action="store_true")
    parser.add_argument("--out")
    options = parser.parse_args()
    classes = compile_renderer()
    world = next((each for each in WORLDS if os.path.exists(os.path.join(output(each), options.design + ".json"))), None)
    if not world:
        raise SystemExit(f"There is no {options.design} yet; run its script first")
    file = os.path.join(output(world), options.design + ".json")
    with open(file) as drawing:
        head = drawing.read(400)
    number = lambda key: int(head.split(f'"{key}":')[1].split(",")[0])
    size, top = number("size"), number("height") + number("bottom")
    if options.at:
        shots = [f"{each}:{each}" for each in options.at]
        name = "at"
    elif options.floors:
        height = size * 0.5 / math.tan(math.radians(37)) + 3
        shots = [f"Layer {f:g}, north is up:{size / 2},{f + 4 + height:.1f},{size / 2 + 0.01},180,89.9,{int(f) + 4}" for f in options.floors]
        name = "floors"
    else:
        shots = views(size, top, number("bottom") - 1 if re.search(r'"type":"(rim|dock|hanging)"', head) and world == "end" or options.bare else 0)
        name = "outside"
    columns = 1 if len(shots) == 1 else 2
    width, tall = (900, 900) if options.floors else (960, 640)
    if columns == 1:
        width, tall = width * 4 // 3, tall * 4 // 3
    out = os.path.abspath(options.out or os.path.join(PICTURES, f"{options.design}-{name}.png"))
    # Three pictures at a time are plenty for one computer
    slot = open(os.path.join(PICTURES, f"slot{os.getpid() % 3}.lock"), "w")
    fcntl.flock(slot, fcntl.LOCK_EX)
    subprocess.run([java("java"), "-Xmx900m", "-XX:ActiveProcessorCount=6", "-Djava.awt.headless=true", f"-Dbare={str(options.bare).lower()}", "-cp", classes + os.pathsep + gson(),
                    "io.github.trentmkelly.abandonedcities.builder.RenderDesign", client(), file, out, options.city or {"nether": "nether_brick", "deep": "white", "hidden": "tuff", "end": end_city(head)}.get(world, "red_brick"), options.walls, options.ending,
                    str(columns), str(width), str(tall), *shots], check=True)
    print(out)


if __name__ == "__main__":
    main()
