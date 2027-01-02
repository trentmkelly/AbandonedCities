package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.FakeTerrain;
import io.github.trentmkelly.abandonedcities.planner.GreatSite;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.Terrain;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class GreatSiteTest {

    private static final int SEA = 63;

    private record Place(FakeTerrain terrain, Planner planner, List<GreatSite> sites) {

        static Place of(long seed) {
            FakeTerrain terrain = new FakeTerrain(seed);
            Planner planner = new Planner(seed, terrain, WorldOptions.DEFAULT, Catalog.of(Realm.OVERWORLD));
            return new Place(terrain, planner, planner.sitesTouching(-20000, -20000, 20000, 20000));
        }

        TestWorld build(GreatSite site, int dx, int dz, int radius, int damage) {
            return new TestWorld(terrain, new WorldBuilder(7, planner, SEA), site.x() + dx, site.z() + dz, radius, new Mood(damage, false));
        }

        GreatSite any(GreatSite.Kind kind) {
            return sites.stream().filter(site -> site.kind() == kind).findFirst().orElseThrow(() -> new AssertionError("No " + kind));
        }
    }

    private static Map<String, Design> designs() {
        return GreatWorks.Stock.of(Map.of(), Map.of()).designs();
    }

    @Test
    void standFarFromEverythingElse() {
        Map<GreatSite.Kind, Integer> kinds = new TreeMap<>();
        for (long seed = 1; seed <= 3; seed++) {
            Place place = Place.of(seed);
            for (GreatSite site : place.sites) {
                kinds.merge(site.kind(), 1, Integer::sum);
                int radius = site.kind().radius;
                for (City city : place.planner.citiesTouching(site.x() - radius, site.z() - radius, site.x() + radius, site.z() + radius)) {
                    assertTrue(Math.hypot(city.x() - site.x(), city.z() - site.z()) > city.radius() + radius, site + " is in " + city.identity().name());
                }
                assertFalse(place.planner.isRoadWithin(site.x(), site.z(), radius), "A road runs through " + site);
                for (GreatSite other : place.sites) {
                    assertTrue(other.equals(site) || Math.max(Math.abs(other.x() - site.x()), Math.abs(other.z() - site.z())) > other.reach() + site.reach(), site + " touches " + other);
                }
            }
        }
        System.out.println(kinds);
        assertEquals(GreatSite.Kind.values().length, kinds.size());
        assertTrue(kinds.values().stream().allMatch(count -> count >= 5), "Some are hardly ever found");
    }

    @Test
    void partsDoNotCollide() {
        Map<String, Design> designs = designs();
        for (GreatSite.Kind kind : GreatSite.Kind.values()) {
            for (long luck = 0; luck < 12; luck++) {
                GreatPlan plan = new GreatPlan(new GreatSite(kind, 0, 0, 0, 70, 60, null, List.of(), luck), designs, (x, z) -> (z + 150) / 5);
                for (int i = 0; i < plan.plots.size(); i++) {
                    GreatPlan.Plot a = plan.plots.get(i);
                    int size = a.design().size;
                    assertTrue(Math.min(a.minX(), a.minZ()) >= -kind.radius && Math.max(a.minX(), a.minZ()) + size <= kind.radius + 1, a.design().id + " is outside of the " + kind);
                    for (GreatPlan.Plot b : plan.plots.subList(0, i)) {
                        int other = b.design().size;
                        assertFalse(a.minX() < b.minX() + other && b.minX() < a.minX() + size && a.minZ() < b.minZ() + other && b.minZ() < a.minZ() + size,
                                a.design().id + " and " + b.design().id + " of the " + kind);
                    }
                    for (GreatPlan.Lane lane : plan.lanes) {
                        assertFalse(lane.minX() < a.minX() + size && a.minX() <= lane.maxX() && lane.minZ() < a.minZ() + size && a.minZ() <= lane.maxZ(),
                                lane + " runs through " + a.design().id);
                    }
                }
                for (GreatPlan.Lane lane : plan.lanes) {
                    assertTrue(Math.min(lane.minX(), lane.minZ()) >= -kind.radius && Math.max(lane.maxX(), lane.maxZ()) <= kind.radius, lane + " leaves the " + kind);
                }
            }
        }
    }

    @Test
    void theyDoNotDependOnOrder() {
        Place place = Place.of(1);
        for (GreatSite.Kind kind : GreatSite.Kind.values()) {
            GreatSite site = place.any(kind);
            Planner fresh = new Planner(1, place.terrain, WorldOptions.DEFAULT, Catalog.of(Realm.OVERWORLD));
            GreatSite again = fresh.sitesTouching(site.x(), site.z(), site.x(), site.z()).getFirst();
            assertEquals(List.of(site.kind(), site.x(), site.z(), site.luck()), List.of(again.kind(), again.x(), again.z(), again.luck()));
            assertEquals(place.build(site, 60, -40, 3, Mood.RUINED).hash(), new Place(place.terrain, fresh, List.of()).build(site, 60, -40, 3, Mood.RUINED).hash());
        }
    }

    /** Beyond its reach nothing may change, and there must be no cliff where it ends. */
    @Test
    void theLandAroundThemIsLeftAlone() {
        Place place = Place.of(1);
        for (GreatSite site : place.sites.subList(0, 4)) {
            for (int[] side : new int[][]{{1, 0}, {0, 1}}) {
                TestWorld world = place.build(site, side[0] * site.reach(), side[1] * site.reach(), 1, Mood.RUINED);
                for (int x = world.minX; x < world.minX + world.size; x++) {
                    for (int z = world.minZ; z < world.minZ + world.size; z++) {
                        int surface = (int) Math.round(place.terrain.height(x, z));
                        assertFalse(world.at(x, surface - 1, z).equals("air"), site + " cuts the land at " + x + " " + z);
                        assertTrue(List.of("air", "water").contains(world.at(x, surface + 1, z)), site + " raises the land at " + x + " " + z);
                    }
                }
            }
        }
    }

    /** Water that stands beside air would pour into the pit as soon as somebody comes close. */
    @Test
    void riversDoNotHangAboveMines() {
        Place place = Place.of(1);
        GreatSite site = place.any(GreatSite.Kind.MINE);
        // A river nobody knew about while this was planned
        Terrain river = new Terrain() {
            @Override
            public double height(int x, int z) {
                double bank = Math.abs(x - site.x() - 30 + 12 * Math.sin(z / 30.0)) - 9;
                return Math.min(place.terrain.height(x, z), SEA - 6 + Math.max(0, bank));
            }

            @Override
            public double temperature(int x, int z) {
                return place.terrain.temperature(x, z);
            }

            @Override
            public double moisture(int x, int z) {
                return place.terrain.moisture(x, z);
            }

            @Override
            public int seaLevel() {
                return SEA;
            }
        };
        TestWorld world = new TestWorld(river, new WorldBuilder(7, place.planner, SEA), site.x(), site.z(), 6, new Mood(Mood.RUINED, false));
        int open = 0;
        int water = 0;
        for (int x = world.minX + 1; x < world.minX + world.size - 1; x++) {
            for (int z = world.minZ + 1; z < world.minZ + world.size - 1; z++) {
                for (int y = 20; y < SEA; y++) {
                    if (!world.at(x, y, z).equals("water")) {
                        continue;
                    }
                    water++;
                    if (List.of(world.at(x + 1, y, z), world.at(x - 1, y, z), world.at(x, y, z + 1), world.at(x, y, z - 1), world.at(x, y - 1, z)).contains("air")) {
                        open++;
                    }
                }
            }
        }
        System.out.println(open + " of " + water + " blocks of water stand beside air");
        assertTrue(open < 20, open + " blocks of water stand beside air");
    }

    /** Starts on the road or deck in front, and looks for every chest. */
    @Test
    void mostOfTheirChestsCanBeReached() {
        mostChests(0);
    }

    @Test
    void mostChestsOfTheOthersCanBeReachedToo() {
        mostChests(1);
    }

    @Test
    void mostChestsOfTheRestCanBeReachedToo() {
        mostChests(2);
    }

    private static void mostChests(int third) {
        Place place = Place.of(1);
        for (GreatSite.Kind kind : GreatSite.Kind.values()) {
            if (kind.ordinal() % 3 != third) {
                continue;
            }
            GreatSite site = place.any(kind);
            TestWorld world = place.build(site, 0, 0, kind.radius / 16 + 1, Mood.WHOLE);
            Map<Integer, Integer> starts = new HashMap<>();
            if (kind == GreatSite.Kind.SEA_PLATFORM) {
                // By boat: whatever stands just above the water
                starts.putAll(world.standingPlaces(site.x(), site.z(), kind.radius - 8, SEA * 2 + 1));
            } else {
                // Somewhere on each of its roads
                GreatPlan plan = new GreatPlan(site, designs(), (x, z) -> {
                    int[] away = GreatSite.turn(x, z, site.turns());
                    return (int) Math.round(place.terrain.height(site.x() + away[0], site.z() + away[1])) + 1 - site.floor();
                });
                plan.lanes.forEach(lane -> {
                    int[] away = GreatSite.turn((lane.minX() + lane.maxX()) / 2, (lane.minZ() + lane.maxZ()) / 2, site.turns());
                    starts.putAll(world.standingPlaces(site.x() + away[0], site.z() + away[1], 1, site.floor() * 2));
                });
                plan.trails.forEach(trail -> {
                    int[] away = GreatSite.turn(trail.points()[1][0], trail.points()[1][1], site.turns());
                    starts.putAll(world.standingPlaces(site.x() + away[0], site.z() + away[1], 1, 2 * (int) place.terrain.height(site.x() + away[0], site.z() + away[1])));
                });
            }
            Set<Long> seen = world.walk(starts);
            List<String> missed = new ArrayList<>();
            int chests = 0;
            for (int x = world.minX; x < world.minX + world.size; x++) {
                for (int z = world.minZ; z < world.minZ + world.size; z++) {
                    for (int y = -20; y < 200; y++) {
                        if (world.at(x, y, z).startsWith("chest")) {
                            chests++;
                            if (!isNear(seen, x, y, z)) {
                                missed.add(x + " " + y + " " + z);
                            }
                        }
                    }
                }
            }
            System.out.println(kind + ": " + (chests - missed.size()) + " of " + chests + " chests, missed " + missed);
            assertTrue(chests >= (kind == GreatSite.Kind.DRILL ? 4 : 15) && missed.size() <= chests * 0.25, kind + " hides " + missed);
        }
    }

    private static boolean isNear(Set<Long> seen, int x, int y, int z) {
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                for (int feet = y * 2 - 4; feet <= y * 2 + 4; feet++) {
                    if (seen.contains(TestWorld.key(x + dx, feet, z + dz))) {
                        return true;
                    }
                }
            }
        }
        return false;
    }
}
