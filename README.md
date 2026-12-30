# Abandoned Cities

A Minecraft mod about ruined cities that were built for a reason, fit the land around them, and ended in a way you can
still read from what is left. For Minecraft 26.4.1 on Fabric and NeoForge.

**Status:** early. The planner draws maps; nothing generates in the game yet.

## Layout

| Module | What it is |
|---|---|
| `planner` | Decides where cities go, who they were and how they are laid out. Plain Java, no Minecraft code. |
| `common` | Shared mod code, compiled against vanilla Minecraft. |
| `fabric`, `neoforge` | Entry points for each loader. |

## Planner rules

- Every answer is a pure function of the seed, the world options and the land nearby. Chunks may ask in any order and
  on any thread, and must always get the same result.
- Decide first, build later. A city's identity is chosen before its layout, and its layout before any block.
- Content is data. Traits and specialty buildings live in `planner/src/main/resources/abandonedcities/planner`.
- No specialty building is guaranteed. Each has a chance, a place it wants to be, and traits that make it more or less
  likely. The tests check that every type can appear and that none always does.

## Commands

```
./gradlew :planner:test
./gradlew :planner:renderMaps -Pseed=1        # writes to maps/
./gradlew :fabric:build :neoforge:build
```

`renderMaps` also takes `-Pspan` (width of the region in blocks), `-Pspacing` (distance between cities) and `-Pcities`
(how many city sheets to draw). On region maps, red road is a bridge or viaduct and purple is a tunnel.
Each city gets an overview and a `-streets` map at one pixel per block, with streets, lots, buildings and subway lines.

It uses a made-up landscape, not real Minecraft terrain.

The first loader build decompiles Minecraft, which can take 5 GB of memory. Set `CI=true` to skip that if you do not need
Minecraft's source in your editor, and avoid `--parallel` for that first build.
