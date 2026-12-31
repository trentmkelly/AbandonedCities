# Abandoned Cities for NeoForge 1.21.1

[Download the JAR](https://github.com/trentmkelly/AbandonedCities/releases/download/v0.1.0-mc1.21.1/abandonedcities-neoforge-1.21.1-0.1.0.jar) · [Release notes](https://github.com/trentmkelly/AbandonedCities/releases/tag/v0.1.0-mc1.21.1)

![Port Calstead on the city map in Minecraft 1.21.1 single-player](../gallery/neoforge-1.21.1-port-calstead.png)

## Install

1. Use **Minecraft Java Edition 1.21.1**, **Java 21** and **NeoForge 21.1.269** or a newer 21.1 build. Testing used 21.1.269.
2. Put `abandonedcities-neoforge-1.21.1-0.1.0.jar` in the instance's `mods/` folder. For multiplayer, install the same JAR on the server and every client. No extra libraries or data packs are needed.
3. Start a new world or back up an existing 1.21.1 world first. Only newly generated chunks get cities. A city that crosses into old terrain can be cut off at the border. Never open a 26.4.1 save with 1.21.1.

Try seed `1` with default settings. In creative mode, fly to **X 1126, Z 1435** to see Port Calstead. Give yourself a city map with `/give @s abandonedcities:city_map` and use it to switch between the city, district and subway views. The regional map is `abandonedcities:region_map`.

With commands enabled, `/abandonedcities` searches the current dimension. Results appear in batches. The first search for distant highways can take about a minute. Generating a lot of distant terrain at once can also cause lag, so give each location time to load before jumping to the next.

The [game rules](../README.md#settings) are in the **Miscellaneous** category on this version. Set spacing before creating the world. For dedicated servers, the defaults are in `config/abandonedcities.json`. Each world keeps its layout settings in its own `abandonedcities.json`.

## What changes on 1.21.1

All three dimensions use the same city plans and building designs as the newer release. Terrain varies between game versions, so locations and individual blocks can differ. The maps, villager trades, custom loot, hidden-city lights and End repairs are included.

- [Materials](src/main/java/io/github/trentmkelly/abandonedcities/legacy/Materials.java) substitutes blocks available in this version. For example, pale oak becomes birch, copper bars become iron bars, and coloured concrete stairs use stairs of a similar colour. A few decorations have different shapes.
- Allays take the place of copper golems. Nautiluses are absent. The loot tables use older equipment where necessary, including diamond swords for spears.
- Biome colours, sounds, spawn lists and particles use the 1.21.1 biome format. Some visual effects differ.

## Build and test

Run `CI=true ./gradlew :neoforge121:build` from the repository root. Gradle selects a Java 21 toolchain for this module. The output is under `neoforge121/build/libs/`. Use `:neoforge121:runClient` or `:neoforge121:runServer` to play in development.

The module compiles the existing planner and builder directly. [shared.gradle](shared.gradle) adapts Minecraft API names and signatures in a generated copy of the shared sources under `build/`. [resources.gradle](resources.gradle) converts the existing biome, loot and trade definitions. Keep gameplay changes in `planner` and `common`. Version-specific mixins, registrations and format conversions live here.

The build runs [MaterialsTest](src/test/java/io/github/trentmkelly/abandonedcities/builder/MaterialsTest.java) against the 1.21.1 block registry. It checks rotated designs, palettes and weathered materials before the generator can fall back to air. Run `./gradlew :planner:test` for the shared generation tests.
