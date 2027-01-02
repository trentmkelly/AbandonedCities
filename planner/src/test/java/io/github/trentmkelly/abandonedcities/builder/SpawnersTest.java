package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.builder.WorldBuilderTest.Place;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Map;
import java.util.TreeMap;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class SpawnersTest {

    private static final int RADIUS = 5;

    private static TestWorld build(Place place, City city, int damage, int spawners) {
        return new TestWorld(place.terrain(), new WorldBuilder(7, place.planner(), place.terrain().seaLevel()), city.x(), city.z(), RADIUS, new Mood(damage, false), spawners);
    }

    @Test
    void nothingElseChanges() {
        for (Realm realm : List.of(Realm.OVERWORLD, Realm.NETHER)) {
            Place place = Place.of(realm, 1);
            City city = place.cities().getFirst();
            TestWorld without = build(place, city, Mood.RUINED, 0);
            TestWorld with = build(place, city, Mood.RUINED, 3);
            assertEquals(with.hash(), build(Place.of(realm, 1), city, Mood.RUINED, 3).hash(), "Not the same twice");
            int count = 0;
            for (int x = with.minX; x < with.minX + with.size; x++) {
                for (int z = with.minZ; z < with.minZ + with.size; z++) {
                    for (int y = -60; y < 300; y++) {
                        String now = with.at(x, y, z);
                        String before = without.at(x, y, z);
                        assertFalse(before.equals("spawner"), "Nobody asked for this one");
                        if (now.equals("spawner")) {
                            count++;
                            assertFalse(TestWorld.passable(before), "Stands in the way at " + x + " " + y + " " + z);
                        } else {
                            assertEquals(before, now);
                        }
                    }
                }
            }
            assertTrue(count > 100, "Only " + count + " in the " + realm);
        }
    }

    @Test
    void everyBuildingGetsSome() {
        Map<String, Integer> mobs = new TreeMap<>();
        for (int damage : new int[]{Mood.WHOLE, Mood.RUINED, Mood.RUBBLE}) {
            int buildings = 0;
            int enough = 0;
            int empty = 0;
            for (long seed = 1; seed <= 2; seed++) {
                Place place = Place.of(seed);
                Site site = place.site(place.cities().getFirst(), damage);
                for (Lot lot : site.layout.lots().lots()) {
                    Structure building = site.structure(lot);
                    if (building == null) {
                        continue;
                    }
                    List<Spawners.Spot> spots = site.spawners(lot, building, 2).spots();
                    buildings++;
                    enough += spots.size() >= 2 ? 1 : 0;
                    empty += spots.isEmpty() ? 1 : 0;
                    for (Spawners.Spot spot : spots) {
                        mobs.merge(spot.mob(), 1, Integer::sum);
                        String block = building.blockAt(spot.x(), spot.y(), spot.z());
                        assertTrue(block != null && !block.equals("air") && !block.startsWith(Building.LOOT), block);
                    }
                }
            }
            System.out.println("Damage " + damage + ": " + buildings + " buildings, " + enough + " with at least 2 spawners, " + empty + " without any");
            assertTrue(enough > buildings * 0.9, "Damage " + damage + ": only " + enough + " of " + buildings);
        }
        System.out.println(mobs);
        assertEquals(3, mobs.size());
        int all = mobs.values().stream().mapToInt(i -> i).sum();
        assertTrue(mobs.values().stream().allMatch(count -> count > all / 4), mobs.toString());
    }

    @Test
    void largeBuildingsHaveMore() {
        Place place = Place.of(1);
        Site site = place.site(place.cities().getFirst());
        int most = 0;
        for (Lot lot : site.layout.lots().lots()) {
            Structure building = site.structure(lot);
            if (building != null) {
                int count = site.spawners(lot, building, 2).spots().size();
                assertTrue(count <= 12, count + " in one building");
                most = Math.max(most, count);
            }
        }
        assertTrue(most >= 6, "At most " + most);
    }
}
