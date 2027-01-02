# Supporting another version of the game

Almost everything this mod does is ordinary Java that has never heard of Minecraft. It lives in two modules:

- `planner` decides what there is and where, and turns it into blocks.
- `core` does everything that happens in the game: placing those blocks, filling maps, watching cities, the command, the settings.

`core` reaches the game only through the interfaces in its package `game`. A version of the game is supported by
providing them, which takes a little under 2,000 lines. There are two such sets now:

| Code | Game | Used by |
|---|---|---|
| `common` | 26.4.1 | `fabric`, `neoforge`, and `paper` without the mixins |
| `neoforge121` | 1.21.1, NeoForge | itself |

Both have the same classes in their package `vanilla`, so when one changes it is easy to see what the other needs.

## What a version provides

| Interface | What it is |
|---|---|
| `Game` | The way in, found as a service (`META-INF/services`). Looks up blocks and creatures by name. |
| `BlockKind`, `RawChunk`, `CityBiome`, `Reader` | Writing the blocks and biomes of a chunk that is being generated, and what the land was like before. |
| `World` | A dimension that is running: blocks, time, things that hang in the air. |
| `Memory` | What is saved with a world. |
| `Leaf`, `Lettering`, `Text` | A map in someone's hand, and words in their language. |
| `Being`, `Resident`, `Phantoms`, `Sound`, `Spark` | Whoever is around, and what they see and hear. |

Beside those, a version has its items, game rules, command and mixins. The mixins are where versions differ the most.

## Adding one

1. Copy the closer of the two sets into a module of its own and list it in `settings.gradle`. `neoforge121/build.gradle` shows how to
   include `planner` and `core`. Both are compiled for Java 21; the game's own classes may need something newer.
2. Repair what does not compile. Never change `core` for the sake of one version: if it cannot say something, the interface is wrong for all of them.
3. Blocks and creatures that the version lacks go into `core/src/main/resources/abandonedcities/stand_ins.json`. Every line whose pattern fits is
   tried in order, and then the stand-ins of the stand-ins, until the game has one. There is one list for all versions, and newer ones simply never
   need it. Its `items` are for loot and trades. Those are swapped during the build, which cannot ask the game, so a version between the two that has
   some of them needs care there.
4. The data in `common/src/main/resources` is the only copy. If the version wants another format, convert it during the build, as `neoforge121/resources.gradle` does.
5. Let it take the exam.

## The exam

```
CI=true ./gradlew :fabric:runExam -Peula=true          # also :neoforge: and :neoforge121:
CI=true ./gradlew :paper:runExam -Peula=true -PpaperJar=path/to/paper.jar
```

This starts a server with a new world in `build/exam` of the module, and takes one or two minutes. It looks up every block, loot table and creature
the mod can ask for, fills maps in every dimension, walks through what can happen in a city and compares the result with the drawings. Then it
writes `world/exam.txt` and stops. The task fails if anything did, or if the log has a warning from this mod. With `-Pagain` it
uses the last world again, which shows whether everything was saved.

`-Peula=true` means that you agree to the [Minecraft EULA](https://aka.ms/MinecraftEULA).

The exam has no players. Look at these yourself: a map in the hand and on the wall, particles, and the creative inventory.

To see whether a change moved any blocks, generate the same places before and after it and use `paper/tools/compare.py`. Ores, moss and plants
are never quite the same twice, even without a change.
