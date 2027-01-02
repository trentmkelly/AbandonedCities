# Abandoned Cities

A Minecraft mod about ruined cities that were built for a reason, fit the land around them, and ended in a way you can
still read from what is left. Available for Minecraft **1.21.1 on [NeoForge](neoforge121/README.md)** and
**26.4.1** on Fabric, NeoForge and [Paper](paper/README.md).

[Download the 1.21.1 NeoForge release](https://github.com/trentmkelly/AbandonedCities/releases/tag/v0.1.0-mc1.21.1) ·
[Download the 26.4.1 builds](https://github.com/trentmkelly/AbandonedCities/releases/tag/v0.1.0)

**Status:** early, but cities generate, in the Overworld, the Nether and the End: streets, buildings with rooms and stairs, more than 70 kinds
of specialty buildings, monuments, subways, highways between cities, small towns beside them, and here and there somebody who still lives there. Far out at sea there is something older.

[![A city in the outer End](gallery/end-needle.jpg)](GALLERY.md)

**[See the gallery](GALLERY.md)** for pictures of the cities, the buildings and the places in between.

On a Paper server you can explore with an unmodified Minecraft Java client, including the maps and repairs.
See the [Paper setup guide](paper/README.md) for the tested server build, world generator settings and differences.

## Towns and highways

Small towns stand along the highways of the Overworld, each for a reason: a farm town with its barns, a mining camp, a fishing village,
a truck stop, a strip of motels. A town is one main street with shops, a few side streets of houses, and fields. It is built like the
closest city, and usually ended like it. A country road joins it to the highway if one is near.

Signs along the highway say how far it is to the next town and city, and billboards advertise what is really there.
Survivors have written on some of them.

## People

Nobody lives in the cities. But a few people get by elsewhere, along the highways of the Overworld:

- **Bridge villages.** A long highway bridge has become a street of huts over the water, with a market, beds, animals and a bell. Six to
  twelve villagers live and work there.
- **Toll bridges.** From afar they look much the same. The people do not.
- **Roadblocks.** Some are held by pillagers, some are a friendly market stall, some have been empty for a long time.
- **Towns that are still lived in.** About one in ten. A scrap wall around the middle, lights on, fields tended.

They are ordinary villagers and pillagers, so they trade, work, sleep and breed like any others, also with other mods. Pillagers who are
defeated do not come back. Game rules turn either off, and another one turns off the game's own villages.

## Far from anywhere

Not everything people built stood in a city. Out in the country, usually a long way from any road, there are things so large that you see them before you
know what they are: cooling towers, a mine with a road spiralling down into it, big wheels against the sky, dishes in a quiet valley, a platform out at
sea, lifts up the side of a mountain. There are eleven kinds, each with somewhere to go in and something at the end of it. Follow a line of pylons, and it
will take you there.

They are about 2800 blocks apart. Very bad [damage](#damage) leaves them standing, so that there is always a way in.

Worlds made before they existed stay without them.

## City maps

Chests in a city may hold a **city map**, most often in libraries and shops. Unfold it to see the streets, the landmarks
and yourself. Use it to turn it over: the whole city, a close-up that follows you, and the subway if there is one. While
you hold it, it names the closest landmarks or stations and points the way. It works in item frames, and the cartography
table copies it.

A city map found in a town shows the closest city.

A **regional map** shows the land for thousands of blocks around: cities with their names, towns, highways, coasts and mountains, and a few small symbols. While you
hold it, it names the closest cities and points the way. It turns up in cities and in ordinary chests of the game, such as shipwrecks, and
in the homes of village cartographers, who also sell both kinds of map.

`/abandonedcities` (for operators) lists the nearest cities, towns, outposts, [enormous things](#far-from-anywhere), sunken, hidden and broken cities of the dimension you are in.

## Cities in the Nether

The Nether has cities of its own, in caverns hollowed out for them: brimstone ports, soul mines, seats of demon lords. They
have their own materials, specialty buildings, loot and endings, and are a biome (`abandonedcities:infernal_city`) with its own fog,
sounds and mobs. Lava runs in the canals. Towers grow down from the ceiling; if one has a shaft to the ground, there is a
ladder in it. Highways between cities cut through rock and cross lava seas on viaducts. Fortresses and bastions keep away.

In a world that already exists, Nether cities appear in chunks that have not been generated yet.

## Sunken cities

Very rarely, on the bed of a deep ocean and at least 640 blocks from any land, lies a city that nobody on land could have built. Rings of land
and water surround an island, and whatever stands on it still shines. Every one is built in white, black or red stone, and is a biome of its own
(`abandonedcities:sunken_city`) with its own mobs.

It is meant to be hard. It is dark, it is far from the surface, and it is guarded. Bring a way to breathe. A few rooms still
hold air, mostly entered from below, and so do the columns of bubbles, though some of those pull you down. The chests are much better than
anywhere on land, and the best one in each large building is hidden.

No highway leads there and no city map shows it. Ocean monuments, shipwrecks and other structures of the game stay out of it.

Existing worlds get sunken cities too, in chunks that have not been generated yet.

## Hidden cities

Some of the cities on land keep a secret. No map shows it and nobody will tell you, but there are ways to notice: a subway station whose
stairs go on when they should end, or a well far from any house with light at the bottom.

There is no monster to beat down there, only a great many rooms to look into. Not everything that is broken has to stay broken. And whoever has been to a
sunken city may find a few things familiar.

Two game rules change what you find, on top of [**Damage to cities**](#damage), which counts here too:

- **Just left** (`abandonedcities:hidden_cities_just_left`), normally on: it looks as if everybody stepped out five minutes ago. Turn it off, and nobody has been
  there for a very long time. It goes with any damage, and like that rule it only affects chunks that have not been generated yet.
- **Repairable light** (`abandonedcities:repairable_sun`), normally on. It can be switched at any time.

Existing worlds get hidden cities too. If the land above one was explored already, only the parts that were not will be there.

## Cities in the End

Far out among the outer islands somebody settled down, and had to make do with what was there: ragged islands, a drop on every side, and nothing that grows but chorus. So they built from
island to island. Streets follow the lie of the land, houses lean out over the edge on brackets, some hang below it like chandeliers, and docks reach into the void. Eight kinds of bridges, from
a bold arch or a hanging bridge to a row of shops, lead across the gaps. No two cities have the same islands, so no two are alike.

Something happened there. Nothing has fallen down yet.

Bring blocks, slow falling or wings, and mind whom you look at. As in other places of this kind, not everything that is broken has to stay broken. The biomes are `abandonedcities:broken_city` and
`abandonedcities:mended_city`.

The game's own end cities keep their distance, or stay away altogether if you turn off `abandonedcities:vanilla_end_cities`. In a world that already exists, cities appear in chunks of the End that have
not been generated yet.

## Settings

Fabric and NeoForge put these game rules on the Create World screen under *More > Game Rules*.
On [Paper](paper/README.md#settings), use the same names without the namespace in the plugin configuration.

| Game rule | Normally | What it does |
|---|---|---|
| `abandonedcities:damage` | 3 | From 0 (nothing is broken) to 6 (nothing but rubble), [see below](#damage). Can be changed later. |
| `abandonedcities:spawners` | 0 | Mob spawners in an ordinary building, from 0 (none) to 10, [see below](#mob-spawners). Can be changed later. |
| `abandonedcities:city_spacing` | 4000 | Average distance between cities, in blocks. 2000 is common, 10000 is very rare. |
| `abandonedcities:towns` | true | Whether there are small towns in the Overworld. |
| `abandonedcities:villager_outposts` | true | Whether villagers live on some bridges, at some roadblocks and in some towns. |
| `abandonedcities:pillager_outposts` | true | Whether pillagers hold some bridges and roads. |
| `abandonedcities:vanilla_villages` | true | Whether the game's own villages are there too. |
| `abandonedcities:megastructures` | true | Whether there are enormous things [far from anywhere](#far-from-anywhere). |
| `abandonedcities:megastructure_spacing` | 2800 | Average distance between them, in blocks. 1000 is the least. |
| `abandonedcities:sunken_cities` | true | Whether there are sunken cities in the deep sea. |
| `abandonedcities:sunken_city_spacing` | 16000 | Average distance between sunken cities, in blocks. Where no sea is deep and wide enough, there is none. |
| `abandonedcities:hidden_cities` | true | Whether there are hidden cities. |
| `abandonedcities:hidden_city_spacing` | 12000 | Average distance between hidden cities, in blocks. |
| `abandonedcities:hidden_cities_just_left` | true | See above. Can be changed later. |
| `abandonedcities:repairable_sun` | true | See above. Can be changed later. |
| `abandonedcities:nether_cities` | true | Whether the Nether has cities. |
| `abandonedcities:nether_city_spacing` | 2400 | Average distance between Nether cities, in Nether blocks. |
| `abandonedcities:nether_city_size` | 420 | Radius of the largest Nether city, in blocks. |
| `abandonedcities:end_cities` | true | Whether there are cities on the outer islands of the End. |
| `abandonedcities:end_city_spacing` | 6000 | Average distance between cities in the End, in blocks. |
| `abandonedcities:mendable_end_cities` | true | See above. Can be changed later. |
| `abandonedcities:vanilla_end_cities` | true | Whether the game's own end cities are there too. Can be changed later, for chunks that have not been generated yet. |

Where cities are is decided when a world is first opened, and kept in `abandonedcities.json` in the world's folder, since
changing it would move every city. Worlds made before a rule existed keep going without what it adds, except for cities in the Nether, in the End, in the sea and below the ground, which get in nobody's way. `config/abandonedcities.json` sets what these rules start with in new worlds.

## Music

Three music discs can be found in the chests of cities, and nowhere else. They are rare: you may leave a city without one. Every kind of city can have
all three, but not equally often. They were made for this mod, each by a small program in [`music`](music/README.md). The Paper plugin does not have them.

## Damage

How much of a city is broken is up to you. The game rule **Damage to cities** (`abandonedcities:damage`) goes from 0 to 6:

| | | What you find |
|---|---|---|
| 0 | Whole | Nothing is broken: whole windows, clean streets, lights on. Cities as they were before their end. |
| 1 | Deserted | Empty for a few years. Dust, weeds and the odd broken window; some lights still burn. |
| 2 | Weathered | Empty for decades. Many windows are gone, but hardly anything has come down. |
| **3** | **Ruined** | **What you get unless you change it.** How bad it is depends on how the city ended. |
| 4 | Battered | Buildings broken open everywhere, burned walls, and craters in the streets. |
| 5 | Shattered | Whole blocks have come down, and little of the rest is complete. |
| 6 | Rubble | Nothing is left but smoking heaps with a few pieces of wall in them. |

![The same street at each step](gallery/damage.jpg)

It is on the Create World screen under *More > Game Rules*, or use `/gamerule abandonedcities:damage 6` in an existing world. It only affects chunks that
have not been generated yet, and moves nothing: the same seed has the same streets and buildings at every step. There is something to find in the rubble too,
and the subway still runs below it. Cities in the sea and below the ground were built to last, so there it only decides how far the damage reaches; those in the End are either whole (0) or
not. Towns in which somebody lives are looked after. What the designers of a specialty building drew into it, such as a survivors' camp, stays for as long as the building does.

Older versions had a game rule `ruined_cities` instead, which was on or off. Worlds and config files that had it off now have a damage of 0.

## Mob spawners

Normally there are none. If you want the cities to fight back, set the game rule **Mob spawners in buildings** (`abandonedcities:spawners`) to how many an ordinary building
should have: 2 is dangerous, 10 is the most. Large buildings have up to six times as many. They sit in walls and floors and send zombies, skeletons or creepers.

Every building in cities and abandoned towns can have them, also in the Nether and [far from anywhere](#far-from-anywhere), but only where there is a room to stand in. Where people still live
there are none, nor are there any in the sea, below the ground and in the End. Like all spawners they need darkness, so a few torches keep them quiet, and so do the lights of a
city without any [damage](#damage).

It only affects chunks that have not been generated yet, and changes nothing else about them.

## Layout

| Module | What it is |
|---|---|
| `planner` | Decides where cities go, who they were and how they are laid out (`planner` package), then turns that into blocks, one chunk at a time (`builder` package). Plain Java, no Minecraft code. |
| `core` | Everything the mod does in the game, such as placing chunks, filling maps and mending cities. Also plain Java: it knows the game only through the interfaces in its package `game`. |
| `common` | Provides those interfaces for 26.4.1, and holds the data and textures of all versions. Compiled against vanilla. |
| `fabric`, `neoforge` | Entry points for the 26.4.1 loaders. |
| [`neoforge121`](neoforge121/README.md) | Provides the same interfaces for Minecraft 1.21.1 with NeoForge. |
| `paper` | Paper plugin, server events and vanilla items. Compiles the same `common` code with Paper hooks in place of mixins. |

[docs/versions.md](docs/versions.md) explains how to support another version of the game.

## Planner rules

- Every answer is a pure function of the seed, the world options and the land nearby. Chunks may ask in any order and
  on any thread, and must always get the same result.
- Decide first, build later. A city's identity is chosen before its layout, and its layout before any block.
- Content is data. Traits and specialty buildings live in `planner/src/main/resources/abandonedcities/planner`.
- A town is planned as a very small city (`Town` holds one), with a planner of its own for streets and landmarks. Highways never depend on
  towns: they are drawn first, and towns settle beside them.
- Outposts (`OutpostPlanner`) come after both: they settle on highways and never move them.
- Sunken cities (`SunkenPlanner`) depend on nothing but the sea: each cell of a wide grid takes its loneliest deep spot, if it is lonely enough.
- Hidden cities (`HiddenPlanner`) each belong to an ordinary city that wanted a subway, and lie beside it, never below any city, where the land is high enough everywhere.
- Great sites (`GreatSitePlanner`) come after everything else on land, and move nothing. Each cell of a grid is looked at from afar for the kind of land each of them needs, and only the most promising
  places get a closer look. `LinePlanner` then leads a power line from a power station to its city.
- Cities in the End (`BrokenPlanner`) look for the largest island with many others close by. They read the same density the game makes its islands from (`Islands`), without generating a chunk.
- `CityMap` and `RegionMap` draw the maps players find. They use the same plan as the builder, so a map is right even where nobody has been.
- No specialty building is guaranteed. Each has a chance, a place it wants to be, and traits that make it more or less
  likely. The tests check that every type can appear and that none always does.

## Builder rules

- Specialty buildings and monuments are drawn by scripts in `designs`, in materials that each city swaps for its own. See `designs/README.md`.
- A building is a function from position to block. Chunks can ask for any part of it, in any order.
- Cities are built right after a chunk's terrain and before its heightmaps, so vanilla lights them and grows plants on
  them like any other land.
- Shapes are measured from the edge of the footprint inwards, which works however crooked the street in front is.
- You must be able to get around. A test walks from the street into buildings, up their stairs and down to the subway and back.
- Every subway line is one closed loop of powered rails, so a minecart can ride it forever. Nothing may be built over it.
- Vanilla lakes are kept away from everything we build (`LakeFeatureMixin`), since they dig into it afterwards.
- Signs, wrecks and poles beside a road come last (`Roadside`), once everything they could stand in the way of is built.
- The planner only knows roughly how high the land is. The ground between lots fills in ponds and caves it did not expect, and eases back to its natural shape beside real water.
- Highways keep their gentle grade right up to the city's streets, on a viaduct or in a tunnel if they must.
- The builder thinks in ordinary blocks and an open sky. In the Nether, `Underworld` first hollows out the cavern and lays the ground, then
  turns those blocks into what the Nether has instead. Only hand-drawn buildings name blocks of the Nether themselves.
- Sunken cities have a builder of their own (`SunkenSite`), measured in rings from the middle (`Basin`). There, no block means water, and air has to be drawn.
  A test looks for leaks and swims to every chest.
- Hidden cities are built by `HiddenSite` in a cavern whose shape is `Hollow`. `HiddenRail` lays the line to them; where the city above has no station to begin in, it ends below a rock fall and
  only the wells are left. `Mood` holds both choices, how much damage and long ago or just now, and may never change where anything is.
- The game cannot light a cavern from one place: light fades by one level with each block. So the sun (`Lantern`) is only what people see. The light itself hangs in the air as invisible light blocks, eight apart,
  and in the biome `hidden_city`. Dark districts are `hidden_city_dark`, which is where monsters are. `Suns` in `core` turns one into the other, chunk by chunk, using the same functions that built the city.
- Cities in the End fit the land, never the other way round. `IslandMap` finds the islands of a city and how far every place is from the edge. `Crossings` picks which of them to join with what kind of
  bridge (`Span`), `Lanes` lays streets that climb no more than half a block at a time, and `BrokenLayout` settles buildings along them, over the edge and below it. `BrokenSite` draws the whole city, and `Shatter` then
  cuts parts of it into pieces and moves them. A test walks the whole city and into every house, and another one goes from the ruin to every place that is needed to mend it.
- Each third of such a city can be whole or not. `Mending` in `core` asks the same functions for both states and changes only what differs, so a mended city is the same, block for block, as one that never broke.
  It leaves alone whatever players changed.
- Great sites are made of many designs. `GreatPlan` says which of them stand where, and what joins them: lanes, rails, pipes, wires. `GreatWorks` shapes the land below them, and eases it back into what was there.
  A pipe or a conveyor belt goes on from a design as whatever was drawn at its edge. Tests walk to the chests, and check that the land around a site is left alone.
- Damage comes from how the city ended and follows from the structure: corners give way, floors sag, panes break whole.

## Commands

```
./gradlew :planner:test :core:test
./gradlew :planner:renderMaps -Pseed=1        # writes to maps/
./gradlew :planner:renderCityMaps -Pseed=1    # the maps players find, also in maps/
./gradlew :planner:renderRegionMaps -Pseed=1  # and the regional ones
./gradlew :planner:renderScene -Pcity=? -Pclient=path/to/minecraft-client.jar
./gradlew :fabric:build :neoforge:build
./gradlew :neoforge121:build                 # Minecraft 1.21.1, Java 21
./gradlew :paper:jar
CI=true ./gradlew :fabric:runExam -Peula=true  # tries everything out on a real server, see docs/versions.md
CI=true ./gradlew :fabric:runClient           # play it; CI=true is explained below
```

`renderMaps` also takes `-Pspan` (width of the region in blocks), `-Pspacing` (distance between cities) and `-Pcities`
(how many city sheets to draw). It also draws the towns of the region. On region maps, red road is a bridge or viaduct and purple is a tunnel.
Each city gets an overview and a `-streets` map at one pixel per block, with streets, lots, buildings and subway lines.

It uses a made-up landscape, not real Minecraft terrain.

`renderScene` takes pictures of blocks without starting the game. `-Pcity=?` lists the cities and towns of `-Pseed`. Then give part of a
name and one or more cameras (and `-Pdamage=0` to `6` for another damage than the usual one, or `-Pnether=true` for a city of the Nether; `-Pcity=sunken` is the closest sunken city, and `-Pdrained=true` lets the water out of it; `-Pcity=hidden` is the first hidden city, with the heights of the world, and `-Precent=true` shows it as its people left it; `-Pend=true` is the first city of a made-up End, also with the heights of the world): `-Pcity=merstead -Pcameras=air:-250,130,250,-135,28`, meaning name:x,height,z,yaw,pitch from
the centre. It reads textures from your own copy of the client, which Loom keeps in `~/.gradle/caches/fabric-loom`. To
photograph a real world, use `-Pseed=saved -Pcity=path/to/region/folder` with in-game coordinates.

The first loader build decompiles Minecraft, which can take 5 GB of memory. Set `CI=true` to skip that if you do not need
Minecraft's source in your editor, and avoid `--parallel` for that first build.

## License

The original code and assets in Abandoned Cities are dedicated to the public domain under [CC0 1.0 Universal](LICENSE). Third-party materials, including Minecraft assets visible in screenshots, retain their respective rights.
