package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.builder.WorldBuilderTest.Place;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import org.junit.jupiter.api.Test;

import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** From a city without a scratch to one that is not there any more. */
class DamageTest {

    private static final int RADIUS = 5;
    private static final Pattern FALLS = Pattern.compile("^(gravel|sand|red_sand)$|_concrete_powder$");

    @Test
    void everyStepLeavesLess() {
        for (long seed = 1; seed <= 2; seed++) {
            Place place = Place.of(seed);
            for (City city : place.cities().subList(0, Math.min(3, place.cities().size()))) {
                long[] left = new long[Mood.RUBBLE + 1];
                for (int damage = Mood.WHOLE; damage <= Mood.RUBBLE; damage++) {
                    left[damage] = standing(place, city, damage);
                }
                System.out.println(city.identity().name() + ", " + city.identity().ending().id() + ": " + java.util.Arrays.toString(left));
                for (int damage = Mood.WEATHERED; damage <= Mood.RUBBLE; damage++) {
                    assertTrue(left[damage] <= left[damage - 1], "More is left at " + damage);
                }
                assertTrue(left[Mood.RUBBLE] < left[Mood.WHOLE] * 0.4, "Too much is left at the end");
            }
        }
    }

    /** Blocks of walls, floors and heaps on lots, from the ground up. */
    private static long standing(Place place, City city, int damage) {
        Site site = place.site(city, damage);
        TestWorld world = place.build(city.x(), city.z(), RADIUS, damage);
        long count = 0;
        for (int x = world.minX; x < world.minX + world.size; x++) {
            for (int z = world.minZ; z < world.minZ + world.size; z++) {
                Structure building = site.layout.lots().isBuilt(x, z) ? site.structure(site.layout.lots().lotAt(x, z)) : null;
                for (int y = building == null ? 999 : building.floor(); y < 300; y++) {
                    count += TestWorld.passable(world.at(x, y, z)) ? 0 : 1;
                }
            }
        }
        return count;
    }

    @Test
    void rubbleIsAllThatIsLeftInTheEnd() {
        for (Realm realm : new Realm[]{Realm.OVERWORLD, Realm.NETHER}) {
            Place place = Place.of(realm, 1);
            for (City city : place.cities()) {
                Map<Integer, Double> heaps = new TreeMap<>();
                for (int damage : new int[]{Mood.DESERTED, Mood.RUINED, Mood.BATTERED, Mood.SHATTERED, Mood.RUBBLE}) {
                    Site site = place.site(city, damage);
                    int all = 0;
                    int fallen = 0;
                    for (Lot lot : site.layout.lots().lots()) {
                        Structure building = site.structure(lot);
                        all += building == null ? 0 : 1;
                        fallen += building != null && building.isHeap() ? 1 : 0;
                    }
                    heaps.put(damage, fallen / (double) all);
                }
                System.out.println(city.identity().name() + ", " + city.identity().ending().id() + ": " + heaps);
                assertEquals(0, heaps.get(Mood.DESERTED));
                assertEquals(0, heaps.get(Mood.RUINED));
                assertTrue(heaps.get(Mood.BATTERED) < 0.3);
                assertTrue(heaps.get(Mood.SHATTERED) > 0.3 && heaps.get(Mood.SHATTERED) < 0.9);
                assertEquals(1, heaps.get(Mood.RUBBLE));
            }
        }
    }

    /** Streets stay passable, and what still stands can still be entered. */
    @Test
    void peopleCanStillWalkThroughShatteredCities() {
        walk(Realm.OVERWORLD, Mood.BATTERED);
        walk(Realm.OVERWORLD, Mood.SHATTERED);
    }

    @Test
    void peopleCanStillWalkThroughRubble() {
        walk(Realm.OVERWORLD, Mood.RUBBLE);
        walk(Realm.NETHER, Mood.RUBBLE);
    }

    @Test
    void peopleCanStillWalkThroughDesertedCities() {
        walk(Realm.OVERWORLD, Mood.DESERTED);
        walk(Realm.NETHER, Mood.SHATTERED);
    }

    private static void walk(Realm realm, int damage) {
        int roads = 0;
        int reachable = 0;
        int buildings = 0;
        int entered = 0;
        int chests = 0;
        for (long seed = 1; seed <= 2; seed++) {
            Place place = Place.of(realm, seed);
            for (City city : place.cities()) {
                TestWorld world = place.build(city.x(), city.z(), RADIUS, damage);
                Site site = place.site(city, damage);
                Set<Long> reached = world.walk(world.standingPlaces(city.x(), city.z(), 14, site.ground.halves(city.x(), city.z())));
                for (int x = world.minX + 20; x < world.minX + world.size - 20; x += 3) {
                    for (int z = world.minZ + 20; z < world.minZ + world.size - 20; z += 3) {
                        Lot lot = site.layout.lots().lotAt(x, z);
                        for (int y = 40; y < 300; y++) {
                            String block = world.at(x, y, z);
                            chests += block.startsWith("chest") ? 1 : 0;
                        }
                        var road = site.layout.lots().roadAt(x, z);
                        if (road == null || road == io.github.trentmkelly.abandonedcities.planner.Street.Kind.CANAL || lot != null) {
                            continue;
                        }
                        roads++;
                        int halves = site.ground.halves(x, z);
                        boolean here = false;
                        for (int feet = halves - 12; feet <= halves + 8; feet++) {
                            here |= reached.contains(TestWorld.key(x, feet, z));
                        }
                        reachable += here ? 1 : 0;
                    }
                }
                for (Lot lot : site.layout.lots().lots()) {
                    Building building = site.building(lot);
                    if (building != null && !building.isHeap() && !building.isRuined() && world.contains(lot.minX() - 8, lot.minZ() - 8) && world.contains(lot.maxX() + 8, lot.maxZ() + 8)) {
                        buildings++;
                        entered += WorldBuilderTest.isReached(building, reached, 0) ? 1 : 0;
                    }
                }
            }
        }
        System.out.printf("%s at %d: %d of %d places on roads can be reached, %d of %d buildings entered, %d chests seen%n", realm, damage, reachable, roads, entered, buildings, chests);
        assertTrue(reachable > roads * 0.85, reachable + " of " + roads + " places on roads can be reached");
        assertTrue(entered >= buildings * 0.85, entered + " of " + buildings + " can be entered");
        assertTrue(chests > 3, "Only " + chests + " chests");
    }

    /** The first neighbour to change would bring it down. Some of that was there before, where a wall had burned. */
    @Test
    void nothingThatFallsHangsInTheAir() {
        Place place = Place.of(1);
        Map<Integer, Map<String, Integer>> hanging = new TreeMap<>();
        int[] fires = new int[Mood.RUBBLE + 1];
        for (int damage = Mood.RUINED; damage <= Mood.RUBBLE; damage++) {
            Map<String, Integer> here = new TreeMap<>();
            for (City city : place.cities()) {
                TestWorld world = place.build(city.x(), city.z(), RADIUS, damage);
                Site site = place.site(city, damage);
                for (int x = world.minX; x < world.minX + world.size; x++) {
                    for (int z = world.minZ; z < world.minZ + world.size; z++) {
                        // Designs may have a hearth of their own
                        boolean heap = site.layout.lots().isBuilt(x, z) && site.structure(site.layout.lots().lotAt(x, z)) instanceof Building building && building.isHeap();
                        for (int y = 62; y < 300; y++) {
                            String block = world.at(x, y, z);
                            if (FALLS.matcher(block).find() && TestWorld.passable(world.at(x, y - 1, z))) {
                                here.merge(block + (heap ? " in a heap" : ""), 1, Integer::sum);
                            }
                            if (heap && block.startsWith("campfire")) {
                                fires[damage]++;
                                assertFalse(TestWorld.passable(world.at(x, y + 1, z)), "Nobody should step into the fire at " + x + " " + y + " " + z);
                            }
                        }
                    }
                }
            }
            hanging.put(damage, here);
        }
        System.out.println("Hanging: " + hanging + ", fires: " + java.util.Arrays.toString(fires));
        int before = hanging.get(Mood.RUINED).values().stream().mapToInt(i -> i).sum();
        for (int damage = Mood.BATTERED; damage <= Mood.RUBBLE; damage++) {
            assertTrue(hanging.get(damage).values().stream().mapToInt(i -> i).sum() <= before, "At " + damage + ": " + hanging);
        }
        assertTrue(fires[Mood.BATTERED] == 0 && fires[Mood.SHATTERED] > 5 && fires[Mood.RUBBLE] > fires[Mood.SHATTERED]);
    }

    @Test
    void orderStillDoesNotMatter() {
        City city = Place.of(1).cities().getFirst();
        for (int damage : new int[]{Mood.DESERTED, Mood.SHATTERED, Mood.RUBBLE}) {
            assertEquals(Place.of(1).build(city.x(), city.z(), 4, damage).hash(), Place.of(1).build(city.x(), city.z(), 4, damage).hash());
        }
    }
}
