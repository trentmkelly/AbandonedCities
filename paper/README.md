# Abandoned Cities for Paper

The plugin runs on the server. Players join with Minecraft Java Edition 26.4.1. They need no mods or resource packs.
The tested combination is **Paper 26.4.1 build 94** and **Java 25**. The plugin uses Paper server internals for
terrain, biomes, map data and repairs. Retest it before changing server versions.

![An unmodified client holding the map of Port Calstead on Paper](../gallery/paper-port-calstead.jpg)

## Install

1. Build from the repository root with `./gradlew :paper:jar`. Put the resulting
   `paper/build/libs/abandonedcities-paper-26.4.1-0.1.0.jar` into the server's `plugins/` directory.
   The jar includes the planner and the data pack. Install only the Paper jar on this server.
2. Start with a fresh world. If you plan to use an existing **Paper** world, stop the server and back it up first.
   Only new chunks get cities, and a city at an old chunk border can end abruptly. There is no save converter
   for Fabric or NeoForge worlds.
3. In `config/paper-global.yml`, set `world-generators` as shown below. Replace the existing empty entry if present.
   For a different `level-name` in `server.properties`, replace the `world` prefix in all three names.
   Set any custom [generation options](#settings) before first use.
4. Start Paper. Expect `[AbandonedCities] world: OVERWORLD` and corresponding lines for the Nether and End.
   Check `/datapack list enabled` for `AbandonedCities/cities`. Keep the plugin installed while using this world
   because the save refers to its biomes and loot tables.

```yaml
world-generators:
  world:
    generator: AbandonedCities
  world_nether:
    generator: AbandonedCities
  world_the_end:
    generator: AbandonedCities
```

The default dimensions work independently. Omit a world from the section to leave its generator alone.
A second custom generator or biome provider for the same world can interfere with placement.

## Play

Run `/abandonedcities` in the dimension you want to explore. It requires `abandonedcities.locate` (operators by default).
The first search can take a while. The server calculates the list off the main thread. For a quick check on seed
`1` with defaults, look for Port Calstead near X 1126, Z 1435.

Hold a city map to see landmarks and directions. Right-click in the air to turn between the city, district and
subway sheets where available. A regional map shows nearby cities and roads. Put the map in your off hand for
a clearer view of the street.

Use a **Warm Crystal** on an empty socket in a hidden city or a broken End city. An ordinary amethyst shard
will not work. Progress and maps are saved with the world.

## Settings

Paper reads `plugins/AbandonedCities/abandonedcities.json` at startup. It fills in missing values with defaults.
You can create this file yourself before the first start. For instance, this makes cities without any damage, closer together.

```json
{
  "city_spacing": 2500,
  "damage": 0
}
```

See [all settings and defaults](../README.md#settings). Drop the `abandonedcities:` prefix from each game rule
when using JSON. The shared generator records placement choices in the world's `abandonedcities.json` on first use.
Keep that file with the save. Editing spacing or toggling city types in the plugin file later will not move them.
Changes to [`damage`](../README.md#damage), [`spawners`](../README.md#mob-spawners), `hidden_cities_just_left`, `vanilla_villages` and `vanilla_end_cities` apply to new chunks
after a restart. The repair switches `repairable_sun` and `mendable_end_cities` also take effect after restarting.

## What differs

- The plugin uses tagged filled maps and amethyst shards. Landmark symbols are drawn into the map pixels using
  the mod's artwork. The Nether pointer tracks the viewer. The vanilla client uses English fallback text.
- Empty sockets look like reinforced deepslate. Filled ones look like pearlescent froglights, which give off
  more light than the custom blocks. The plugin marks socket positions in chunk data so ordinary blocks of
  those materials remain usable.
- There are no music discs. A plugin cannot send new music to unmodified clients.
- The plugin adapts the mod's loot and trade data during the build. For regional maps in vanilla chests it
  uses the shared drop chances with Paper's loot event. Individual rolls can differ.
- Paper screens structure starts individually. The mod screens whole structure sets. Decoration order, caves,
  plants, flowing water and neighboring block updates can differ between saves, even with the same seed.
  Generating distant areas all at once can cause noticeable pauses. Test on a copy before opening a busy server.
- This build targets standard Paper worlds. Custom terrain plugins, Folia and other Minecraft versions are untested.

## How the port works

The `planner` module remains the only implementation of the layouts, buildings and drawings, and `core` of what
happens in the game. The plugin compiles the same `common` sources as the loaders, excluding mixins. `CityGenerator` lets Paper build the terrain, supplies
the city's biomes and calls `CityWorld.build` in the last terrain callback. `CityDecorations` runs Paper's own
decoration pass with extra placement filters for lakes, dungeons and geodes. It shares the mod's exclusion checks.
`PaperMaps` adapts item storage and display. The same map readers, `Suns` and `Mending` run on all three platforms.

## Reproduce the comparison

Use two empty servers on Minecraft 26.4.1 with `level-seed=1`, the same settings, and default region compression.
Run the Fabric mod on one and this plugin on the other. From the repository root, use
`uv run --script paper/tools/compare.py --commands` to print commands for both consoles. Issue them one at a time,
letting each area finish generating. Wait for the save, stop both servers, then run the following command.

```sh
uv run --script paper/tools/compare.py /path/to/fabric/world /path/to/paper/world
```

Python 3.10 or newer with `nbtlib==2.0.4` also works. The tool reads the saves without changing them.
It rejects missing or unfinished chunks, a different seed or conflicting saved generation settings.
It compares every block state including properties, biome cells, and the positions, types, tables and seeds of
unopened loot containers. It does not compare entities, opened loot, lighting, scheduled ticks or player data.

### Seed 1 results

The test covered nine groups of 25 chunks each. They include Port Calstead, a sunken city, a hidden city,
Charmoor in the Nether, two parts of a broken End city including its repair site, Normarch Mill, a highway
junction and a bridge. Both runs used the same 225 chunks, with 19,660,800 block positions per run.
The second run used fresh worlds with `ruined_cities` (now `damage`), `hidden_cities_just_left` and `vanilla_villages` set to
`false` on both loaders. These are measurements of those saves. Feature placement and updates can vary on a rerun.

| Measure | Default settings | Intact cities |
|---|---:|---:|
| Matching block states where either save had a non-air block | 5,238,325 / 5,278,175 (99.2450%) | 5,297,809 / 5,331,889 (99.3608%) |
| Matching states including air | 99.7973% | 99.8267% |
| Differing biome cells | 0 | 0 |
| Matching city loot records | 92 / 92 | 91 / 91 |
| Additional vanilla dungeon chests on Paper | 2 | 2 |

The largest differences were in the lush caves under Port Calstead and the trees and vines near the bridge.
The Nether and outer End samples matched exactly. At the End repair site, only the three socket blocks
differed. The totals count those replacements as differences.

A separate survival test used a vanilla client to fit crystals in a hidden city and an End city.
Both sockets stayed filled after a restart. City, district, subway and regional maps displayed on the same
client, and the regional sheet reopened at its saved scale.
