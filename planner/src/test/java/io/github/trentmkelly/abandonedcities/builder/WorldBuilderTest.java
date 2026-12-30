package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityLayout;
import io.github.trentmkelly.abandonedcities.planner.FakeTerrain;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Subway;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;
import org.junit.jupiter.api.Test;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class WorldBuilderTest {

    private record Place(FakeTerrain terrain, Planner planner, List<City> cities) {

        static Place of(long seed) {
            FakeTerrain terrain = new FakeTerrain(seed);
            Planner planner = new Planner(seed, terrain, WorldOptions.DEFAULT, Catalog.builtIn());
            return new Place(terrain, planner, planner.citiesIn(-5000, -5000, 5000, 5000));
        }

        TestWorld build(int x, int z, int radius) {
            return new TestWorld(terrain, new WorldBuilder(7, planner, terrain.seaLevel()), x, z, radius);
        }

        Site site(City city) {
            return new Site(7, planner.layout(city), Palette.all().get(city.identity().material().id()), Palette.worn());
        }
    }

    @Test
    void chunksDoNotDependOnOrder() {
        City city = Place.of(1).cities.getFirst();
        // Chunks are built in parallel, so two fresh worlds never see the same order
        assertEquals(Place.of(1).build(city.x(), city.z(), 5).hash(), Place.of(1).build(city.x(), city.z(), 5).hash());
    }

    @Test
    void mostBuildingsCanBeExplored() {
        int buildings = 0;
        int entered = 0;
        int climbed = 0;
        for (long seed = 1; seed <= 3; seed++) {
            Place place = Place.of(seed);
            for (City city : place.cities) {
                TestWorld world = place.build(city.x(), city.z(), 5);
                Site site = place.site(city);
                Set<Long> reached = world.walk(world.standingPlaces(city.x(), city.z(), 12, site.ground.halves(city.x(), city.z())));
                assertTrue(reached.size() > 1000, city.identity().name() + ": only got to " + reached.size() + " places");
                for (Lot lot : site.layout.lots().lots()) {
                    Building building = site.building(lot);
                    if (building == null || building.isRuined() || !world.contains(lot.minX() - 8, lot.minZ() - 8) || !world.contains(lot.maxX() + 8, lot.maxZ() + 8)) {
                        continue;
                    }
                    buildings++;
                    entered += isReached(building, reached, 0) ? 1 : 0;
                    climbed += isReached(building, reached, building.storeys() - 1) ? 1 : 0;
                }
            }
        }
        System.out.printf("Of %d buildings, %d can be entered and %d climbed to the top floor%n", buildings, entered, climbed);
        assertTrue(entered > buildings * 0.95, entered + " of " + buildings + " can be entered");
        assertTrue(climbed > buildings * 0.93, climbed + " of " + buildings + " can be climbed");
    }

    private static boolean isReached(Building building, Set<Long> reached, int storey) {
        for (int x = building.minX(); x <= building.lot.maxX(); x++) {
            for (int z = building.minZ(); z <= building.lot.maxZ(); z++) {
                int feet = building.floorOf(storey) * 2;
                if (building.stands(x, feet, z, storey) && reached.contains(TestWorld.key(x, feet, z))) {
                    return true;
                }
            }
        }
        return false;
    }

    /** True if every line's platform was reached. */
    private static boolean isReached(Site site, Set<Long> reached, Subway.Station station) {
        List<int[]> platforms = site.subway.platforms(station);
        return !platforms.isEmpty() && platforms.stream().allMatch(platform -> {
            for (int dx = -9; dx <= 9; dx++) {
                for (int dz = -9; dz <= 9; dz++) {
                    if (reached.contains(TestWorld.key(platform[0] + dx, platform[2] * 2, platform[1] + dz))) {
                        return true;
                    }
                }
            }
            return false;
        });
    }

    @Test
    void platformsCanBeReachedFromTheStreet() {
        int stations = 0;
        int reachable = 0;
        for (long seed = 1; seed <= 3; seed++) {
            Place place = Place.of(seed);
            for (City city : place.cities) {
                CityLayout layout = place.planner.layout(city);
                Site site = place.site(city);
                for (Subway.Station station : layout.subway().stations().stream().limit(7).toList()) {
                    TestWorld world = place.build(station.x(), station.z(), 3);
                    Set<Long> reached = world.walk(world.standingPlaces(station.x(), station.z(), 14, site.ground.halves(station.x(), station.z())));
                    stations++;
                    reachable += isReached(site, reached, station) ? 1 : 0;
                }
            }
        }
        System.out.printf("%d of %d stations can be reached%n", reachable, stations);
        assertTrue(stations > 20, "Only " + stations + " stations to test with");
        assertTrue(reachable > stations * 0.9, reachable + " of " + stations + " can be reached");
    }

    @Test
    void everyLootTableIsUsed() {
        Set<String> loot = new HashSet<>();
        Place place = Place.of(2);
        for (City city : place.cities) {
            for (Lot.Use use : List.of(Lot.Use.WAREHOUSE, Lot.Use.OFFICES)) {
                place.planner.layout(city).lots().lots().stream().filter(lot -> lot.use() == use).findFirst()
                        .ifPresent(lot -> loot.addAll(place.build(lot.minX(), lot.minZ(), 3).loot));
            }
        }
        assertEquals(Set.of("home", "shop", "office", "warehouse"), loot);
    }
}
