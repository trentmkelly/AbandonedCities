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

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class PlannerTest {

    private static final Catalog CATALOG = Catalog.builtIn();
    private static final int HALF = 10_000;

    /** Plans for every city in several different worlds. */
    private static List<CityPlan> plans;
    private static List<CityPlan> netherPlans;

    private static Planner planner(long seed) {
        return new Planner(seed, new FakeTerrain(seed), WorldOptions.DEFAULT, CATALOG);
    }

    private static Planner netherPlanner(long seed) {
        return new Planner(seed, new NetherTerrain(seed), WorldOptions.forNether(2400, 420), Catalog.of(Realm.NETHER));
    }

    @BeforeAll
    static void planManyCities() {
        plans = IntStream.range(100, 112).parallel().mapToObj(seed -> {
            Planner planner = planner(seed);
            return planner.citiesIn(-HALF, -HALF, HALF, HALF).stream().map(planner::plan).toList();
        }).flatMap(List::stream).toList();
        assertTrue(plans.size() > 100, "Only " + plans.size() + " cities to test with");
        netherPlans = IntStream.range(100, 106).parallel().mapToObj(seed -> {
            Planner planner = netherPlanner(seed);
            return planner.citiesIn(-HALF / 2, -HALF / 2, HALF / 2, HALF / 2).stream().map(planner::plan).toList();
        }).flatMap(List::stream).toList();
        assertTrue(netherPlans.size() > 60, "Only " + netherPlans.size() + " Nether cities to test with");
    }

    @Test
    void askingInAnotherOrderChangesNothing() {
        Planner forwards = planner(7);
        List<Highway> expected = forwards.highwaysNear(-6000, -6000, 6000, 6000);
        assertFalse(expected.isEmpty());

        // A fresh planner, asked about small areas at random, as chunk generation would
        Planner scattered = planner(7);
        List<int[]> tiles = new ArrayList<>();
        for (int x = -6000; x < 6000; x += 1500) {
            for (int z = -6000; z < 6000; z += 1500) {
                tiles.add(new int[]{x, z});
            }
        }
        Collections.shuffle(tiles, new Random(1));
        Set<City> cities = new HashSet<>();
        Set<Highway> highways = new HashSet<>();
        for (int[] tile : tiles) {
            highways.addAll(scattered.highwaysNear(tile[0], tile[1], tile[0] + 1499, tile[1] + 1499));
            cities.addAll(scattered.citiesIn(tile[0], tile[1], tile[0] + 1499, tile[1] + 1499));
        }
        assertTrue(highways.containsAll(expected) && expected.containsAll(highways));
        List<City> all = forwards.citiesIn(-6000, -6000, 5999, 5999);
        assertEquals(new HashSet<>(all), cities);
        assertEquals(forwards.plan(all.getFirst()).landmarks(), scattered.plan(all.getFirst()).landmarks());
    }

    @Test
    void everyHighwayIsFoundFromAnyPlaceItPasses() {
        Planner planner = planner(3);
        for (Highway highway : planner.highwaysNear(-4000, -4000, 4000, 4000)) {
            for (Road.Point point : highway.road().points()) {
                assertTrue(planner.highwaysNear(point.x(), point.z(), point.x(), point.z()).contains(highway),
                        "Lost the road from " + highway.from().name() + " at " + point);
            }
        }
    }

    @Test
    void differentSeedsPutCitiesInDifferentPlaces() {
        // Same land both times, so only the seed can make the difference
        Terrain land = new FakeTerrain(1);
        assertNotEquals(new Planner(1, land, WorldOptions.DEFAULT, CATALOG).citiesIn(-HALF, -HALF, HALF, HALF),
                new Planner(2, land, WorldOptions.DEFAULT, CATALOG).citiesIn(-HALF, -HALF, HALF, HALF));
    }

    @Test
    void highwaysStayGentleAndAboveWater() {
        Planner planner = planner(5);
        Terrain land = new FakeTerrain(5);
        for (Highway highway : planner.highwaysNear(-HALF, -HALF, HALF, HALF)) {
            List<Road.Point> points = highway.road().points();
            for (int i = 0; i < points.size(); i++) {
                Road.Point point = points.get(i);
                assertTrue(point.y() > land.seaLevel() - 0.001 || point.kind() == Road.Kind.TUNNEL, point.toString());
                if (i > 0) {
                    double climb = Math.abs(point.y() - points.get(i - 1).y());
                    assertTrue(climb < 2.5, "Climbs " + climb + " blocks at " + point);
                }
            }
        }
    }

    @Test
    void citiesDoNotRunIntoTheEdgeOfTheirPlan() {
        for (CityPlan plan : plans) {
            City city = plan.city();
            int reach = city.radius() * CityPlan.REACH_PERCENT / 100 / CityPlan.CELL * CityPlan.CELL;
            for (int d = -reach; d <= reach; d += CityPlan.CELL) {
                for (int[] edge : new int[][]{{d, -reach}, {d, reach}, {-reach, d}, {reach, d}}) {
                    assertEquals(CityPlan.District.NONE, plan.districtAt(city.x() + edge[0], city.z() + edge[1]), city.name());
                }
            }
        }
    }

    @Test
    void landmarksAreOnDryLandInsideTheCity() {
        for (CityPlan plan : plans) {
            for (CityPlan.Landmark landmark : plan.landmarks()) {
                assertNotEquals(CityPlan.District.NONE, plan.districtAt(landmark.x(), landmark.z()),
                        landmark.type().id() + " in " + plan.city().name());
            }
        }
    }

    @Test
    void everyLandmarkIsPossibleButNoneIsGuaranteed() {
        checkLandmarks(CATALOG, plans);
        checkLandmarks(Catalog.of(Realm.NETHER), netherPlans);
    }

    private static void checkLandmarks(Catalog catalog, List<CityPlan> plans) {
        Map<String, Integer> counts = new HashMap<>();
        for (CityPlan plan : plans) {
            plan.landmarks().stream().map(l -> l.type().id()).distinct().forEach(id -> counts.merge(id, 1, Integer::sum));
        }
        System.out.println("Share of " + plans.size() + " cities with each landmark:");
        for (LandmarkType type : catalog.landmarks()) {
            int count = counts.getOrDefault(type.id(), 0);
            System.out.printf("  %-16s %3d%%%n", type.id(), count * 100 / plans.size());
            assertTrue(count > 0, type.id() + " never appears");
            assertTrue(count < plans.size(), type.id() + " always appears");
        }
    }

    @Test
    void everyTraitCanBeChosen() {
        checkTraits(CATALOG, plans);
        checkTraits(Catalog.of(Realm.NETHER), netherPlans);
    }

    private static void checkTraits(Catalog catalog, List<CityPlan> plans) {
        Map<String, Integer> counts = new HashMap<>();
        plans.forEach(plan -> plan.city().identity().ids().forEach(id -> counts.merge(id, 1, Integer::sum)));
        for (List<Trait> kind : List.of(catalog.purposes(), catalog.materials(), catalog.traditions(), catalog.fortunes(),
                catalog.endings(), catalog.quirks())) {
            StringBuilder line = new StringBuilder();
            for (Trait trait : kind) {
                int count = counts.getOrDefault(trait.id(), 0);
                line.append(trait.id()).append(' ').append(count * 100 / plans.size()).append("%  ");
                assertTrue(count > 0, trait.id() + " never appears");
            }
            System.out.println(line);
        }
    }

    /** Nothing in the Nether may be taller than the cavern, or be found under a roof that is too low for a street. */
    @Test
    void netherCitiesFitTheirCaverns() {
        Planner planner = netherPlanner(3);
        for (City city : planner.citiesIn(-4000, -4000, 4000, 4000)) {
            CityLayout layout = planner.layout(city);
            for (int x = layout.plan().minX(); x < layout.plan().minX() + layout.plan().width(); x += 3) {
                for (int z = layout.plan().minZ(); z < layout.plan().minZ() + layout.plan().width(); z += 3) {
                    Lot lot = layout.lots().lotAt(x, z);
                    if (lot == null && layout.lots().roadAt(x, z) == null) {
                        continue;
                    }
                    double floor = layout.plan().heightAt(x, z);
                    int roof = layout.cavern().roofAt(x, z, floor);
                    String at = city.name() + ": the roof is at " + roof + " over " + x + " " + floor + " " + z + " " + lot;
                    assertTrue(roof - floor > 8, at);
                    if (layout.lots().isBuilt(x, z) && lot.landmark() < 0) {
                        assertTrue(lot.ground() + lot.storeys() * 4 < roof, at);
                    }
                }
            }
            assertTrue(layout.cavern().openness(city.x() + city.radius() * 2.5, city.z()) == 0, city.name() + " goes on for ever");
        }
    }
}
