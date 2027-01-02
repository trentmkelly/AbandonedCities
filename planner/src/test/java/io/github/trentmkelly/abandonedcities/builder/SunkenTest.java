package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.FakeTerrain;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.SunkenCity;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.BitSet;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class SunkenTest {

    private static final int SEA = 63;
    private static final int LOWEST = -30;
    private static final int[][] SIDES = {{1, 0, 0}, {-1, 0, 0}, {0, 0, 1}, {0, 0, -1}, {0, 1, 0}, {0, -1, 0}};

    private record Place(FakeTerrain terrain, Planner planner, SunkenCity city) {

        static Place of(long seed) {
            FakeTerrain terrain = new FakeTerrain(seed);
            Planner planner = new Planner(seed, terrain, WorldOptions.DEFAULT, Catalog.of(Realm.OVERWORLD));
            return new Place(terrain, planner, planner.sunkenTouching(-40000, -40000, 40000, 40000).getFirst());
        }

        TestWorld build(int dx, int dz, int radius, int damage) {
            return new TestWorld(terrain, new WorldBuilder(7, planner, SEA), city.x() + dx, city.z() + dz, radius, new Mood(damage, false));
        }
    }

    @Test
    void lieFarFromAnyLand() {
        int found = 0;
        for (long seed = 1; seed <= 6; seed++) {
            FakeTerrain terrain = new FakeTerrain(seed);
            for (SunkenCity city : new Planner(seed, terrain, WorldOptions.DEFAULT, Catalog.of(Realm.OVERWORLD)).sunkenTouching(-40000, -40000, 40000, 40000)) {
                found++;
                for (int dx = -600; dx <= 600; dx += 40) {
                    for (int dz = -600; dz <= 600; dz += 40) {
                        assertTrue(Math.hypot(dx, dz) > 600 || terrain.height(city.x() + dx, city.z() + dz) < SEA, city + " has land beside it");
                    }
                }
            }
        }
        System.out.println(found + " sunken cities");
        assertTrue(found > 5);
    }

    @Test
    void theyDoNotDependOnOrder() {
        for (int[] at : new int[][]{{0, 0}, {120, 120}, {-180, 40}}) {
            assertEquals(Place.of(1).build(at[0], at[1], 3, Mood.RUINED).hash(), Place.of(1).build(at[0], at[1], 3, Mood.RUINED).hash());
        }
    }

    @Test
    void buildingsKeepTheirDistance() {
        for (long seed = 1; seed <= 4; seed++) {
            Place place = Place.of(seed);
            List<SunkenLot> lots = new WorldBuilder(7, place.planner, SEA).sunken(place.city, Mood.RUINED).lots();
            Map<String, Integer> kinds = new TreeMap<>();
            for (int i = 0; i < lots.size(); i++) {
                kinds.merge(lots.get(i).design.type, 1, Integer::sum);
                assertTrue(lots.get(i).top() < SEA - 1, lots.get(i).design.id + " reaches out of the sea");
                for (int k = 0; k < i; k++) {
                    assertFalse(lots.get(i).overlaps(lots.get(k), 0), lots.get(i).design.id + " and " + lots.get(k).design.id);
                }
            }
            System.out.println(kinds);
            assertEquals(1, kinds.get("heart"));
            assertTrue(kinds.get("home") > 40, "Only " + kinds);
        }
    }

    /** Nothing rises out of the sea, no room with air has a leak, and nearly every chest can be reached. */
    @Test
    void ruinsAreSound() {
        explore(Place.of(1), Mood.RUINED);
    }

    @Test
    void intactOnesAreSoundToo() {
        explore(Place.of(2), Mood.WHOLE);
    }

    @Test
    void soAreTheWorst() {
        explore(Place.of(1), Mood.RUBBLE);
        explore(Place.of(4), Mood.RUBBLE);
    }

    @Test
    void andThoseInBetween() {
        explore(Place.of(2), Mood.DESERTED);
        explore(Place.of(1), Mood.SHATTERED);
    }

    private static void explore(Place place, int damage) {
        TestWorld world = place.build(0, 0, 14, damage);
        List<String> wrong = new ArrayList<>();
        List<int[]> chests = new ArrayList<>();
        int air = 0;
        int beacons = 0;
        for (int x = world.minX; x < world.minX + world.size; x++) {
            for (int z = world.minZ; z < world.minZ + world.size; z++) {
                assertTrue(world.at(x, SEA, z).equals("air") && world.at(x, SEA - 1, z).equals("water"), "Something floats at %d, %d".formatted(x, z));
                for (int y = LOWEST; y < SEA - 1; y++) {
                    String block = world.at(x, y, z);
                    if (block.equals("air")) {
                        air++;
                        for (int i = 0; i < 5; i++) {
                            String beside = world.at(x + SIDES[i][0], y + SIDES[i][1], z + SIDES[i][2]);
                            if (beside.equals("water") || beside.contains("waterlogged=true")) {
                                wrong.add("leak from %s at %d,%d,%d".formatted(beside, x, y, z));
                            }
                        }
                    } else if (block.startsWith("chest")) {
                        chests.add(new int[]{x, y, z});
                    } else if (block.equals("beacon")) {
                        beacons++;
                        for (int up = y + 1; up < SEA; up++) {
                            String above = world.at(x, up, z);
                            if (!above.equals("water") && !above.equals("air") && !above.contains("glass")) {
                                wrong.add("the beam ends at " + above);
                            }
                        }
                    }
                }
            }
        }
        List<SunkenLot> lots = new WorldBuilder(7, place.planner, SEA).sunken(place.city, damage).lots();
        BitSet reached = swim(world);
        long shut = chests.stream().filter(at -> {
            for (int[] side : SIDES) {
                if (reached.get(index(world, at[0] + side[0], at[1] + side[1], at[2] + side[2]))) {
                    return false;
                }
            }
            wrong.add("closed chest at %d,%d,%d in %s".formatted(at[0], at[1], at[2],
                    lots.stream().filter(lot -> lot.contains(at[0], at[2])).map(lot -> lot.design.id).findFirst().orElse("the open")));
            return true;
        }).count();
        Map<String, Integer> alive = new TreeMap<>();
        world.residents.forEach(one -> alive.merge(one.kind(), 1, Integer::sum));
        System.out.printf("%d chests of which %d are closed, %d places with air, %d beacons, %s; %s%n", chests.size(), shut, air, beacons, alive,
                wrong.subList(0, Math.min(6, wrong.size())));
        assertEquals(1, beacons);
        assertTrue(air > 100 && chests.size() > 80);
        assertTrue(shut <= chests.size() / 40);
        assertEquals(shut, wrong.size(), "Something is wrong: " + wrong.subList(0, Math.min(20, wrong.size())));
    }

    private static int index(TestWorld world, int x, int y, int z) {
        return x - world.minX + (z - world.minZ) * world.size + (y - LOWEST) * world.size * world.size;
    }

    /** Everywhere a swimmer can get to from the surface. */
    private static BitSet swim(TestWorld world) {
        int layer = world.size * world.size;
        BitSet seen = new BitSet(layer * (SEA - LOWEST));
        int[] open = new int[layer * (SEA - LOWEST)];
        int count = 0;
        int last = 0;
        open[last++] = index(world, world.minX, SEA - 1, world.minZ);
        seen.set(open[0]);
        while (count < last) {
            int at = open[count++];
            int x = world.minX + at % world.size;
            int z = world.minZ + at / world.size % world.size;
            int y = LOWEST + at / layer;
            for (int[] side : SIDES) {
                int nx = x + side[0];
                int ny = y + side[1];
                int nz = z + side[2];
                if (world.contains(nx, nz) && ny >= LOWEST && ny < SEA) {
                    int next = index(world, nx, ny, nz);
                    if (!seen.get(next) && TestWorld.passable(world.at(nx, ny, nz))) {
                        seen.set(next);
                        open[last++] = next;
                    }
                }
            }
        }
        return seen;
    }
}
