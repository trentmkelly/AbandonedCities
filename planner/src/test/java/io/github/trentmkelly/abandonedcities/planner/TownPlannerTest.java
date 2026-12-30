package io.github.trentmkelly.abandonedcities.planner;

import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.stream.IntStream;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class TownPlannerTest {

    private static final Catalog CATALOG = Catalog.builtIn();
    private static final int HALF = 8000;

    private record World(Planner planner, List<Town> towns) {
    }

    private static List<World> worlds;

    private static Planner planner(long seed) {
        return new Planner(seed, new FakeTerrain(seed), WorldOptions.DEFAULT, CATALOG);
    }

    @BeforeAll
    static void planManyTowns() {
        worlds = IntStream.range(100, 108).parallel().mapToObj(seed -> {
            Planner planner = planner(seed);
            return new World(planner, planner.townsIn(-HALF, -HALF, HALF, HALF));
        }).toList();
        int towns = worlds.stream().mapToInt(world -> world.towns.size()).sum();
        assertTrue(towns > 200, "Only " + towns + " towns to test with");
    }

    @Test
    void askingInAnotherOrderChangesNothing() {
        Planner forwards = planner(7);
        List<Town> expected = forwards.townsIn(-4000, -4000, 3999, 3999);
        Planner scattered = planner(7);
        List<int[]> tiles = new ArrayList<>();
        for (int x = -4000; x < 4000; x += 1000) {
            for (int z = -4000; z < 4000; z += 1000) {
                tiles.add(new int[]{x, z});
            }
        }
        Collections.shuffle(tiles, new Random(1));
        Set<Town> found = new HashSet<>();
        for (int[] tile : tiles) {
            scattered.highwaysNear(tile[0], tile[1], tile[0] + 15, tile[1] + 15).forEach(scattered::townsOn);
            found.addAll(scattered.townsIn(tile[0], tile[1], tile[0] + 999, tile[1] + 999));
        }
        assertEquals(new HashSet<>(expected), found);
        for (Town town : expected) {
            assertEquals(forwards.roadTo(town), scattered.roadTo(town));
            assertEquals(forwards.layout(town).lots().lots(), scattered.layout(town).lots().lots());
        }
    }

    @Test
    void townsAreFoundFromAnyPlaceTheirRoadPasses() {
        for (World world : worlds.subList(0, 3)) {
            for (Town town : world.towns) {
                Road road = world.planner.roadTo(town);
                for (Road.Point point : road == null ? List.<Road.Point>of() : road.points()) {
                    assertTrue(world.planner.townsTouching(point.x(), point.z(), point.x(), point.z()).contains(town), "Lost the road from " + town.name() + " at " + point);
                    assertTrue(world.planner.isRoadWithin(point.x() + 3, point.z() + 3, 10));
                }
            }
        }
    }

    @Test
    void townsKeepTheirDistance() {
        for (World world : worlds) {
            for (Town town : world.towns) {
                for (City city : world.planner.citiesTouching(town.x() - town.radius(), town.z() - town.radius(), town.x() + town.radius(), town.z() + town.radius())) {
                    double distance = Math.hypot(city.x() - town.x(), city.z() - town.z());
                    assertTrue(distance > city.radius() * 1.5 + town.radius(), town.name() + " is part of " + city.name());
                }
                for (Town other : world.towns) {
                    double distance = Math.hypot(other.x() - town.x(), other.z() - town.z());
                    assertTrue(other == town || distance > town.radius() + other.radius(), town.name() + " runs into " + other.name());
                }
            }
        }
    }

    /** The highway goes past a town, never through its houses. */
    @Test
    void highwaysStayOutOfTowns() {
        int towns = 0;
        int crossed = 0;
        for (World world : worlds.subList(0, 4)) {
            for (Town town : world.towns) {
                LotMap lots = world.planner.layout(town).lots();
                towns++;
                boolean hit = false;
                for (Highway highway : world.planner.highwaysNear(town.x() - 300, town.z() - 300, town.x() + 300, town.z() + 300)) {
                    for (Road.Point point : highway.road().points()) {
                        hit |= Math.hypot(point.x() - town.x(), point.z() - town.z()) < town.reach() && lots.isBuilt(point.x(), point.z());
                    }
                }
                crossed += hit ? 1 : 0;
            }
        }
        assertEquals(0, crossed, "of " + towns + " towns have a highway through a building");
    }

    @Test
    void everyKindOfTownAndLandmarkIsPossible() {
        Map<String, Integer> counts = new HashMap<>();
        int towns = 0;
        int joined = 0;
        for (World world : worlds) {
            for (Town town : world.towns) {
                towns++;
                joined += town.access().highway() == null ? 0 : 1;
                counts.merge(town.place().identity().purpose().id(), 1, Integer::sum);
                world.planner.plan(town).landmarks().stream().map(landmark -> landmark.type().id()).distinct().forEach(id -> counts.merge(id, 1, Integer::sum));
            }
        }
        System.out.println(joined + " of " + towns + " towns have a road to a highway");
        for (String id : Stream.concat(CATALOG.trades().stream().map(Trait::id), CATALOG.townLandmarks().stream().map(LandmarkType::id)).toList()) {
            int count = counts.getOrDefault(id, 0);
            System.out.printf("  %-18s %3d%%%n", id, count * 100 / towns);
            assertTrue(count > 0, id + " never appears");
            assertTrue(count < towns, id + " always appears");
        }
    }
}
