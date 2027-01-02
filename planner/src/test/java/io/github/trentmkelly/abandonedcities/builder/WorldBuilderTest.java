package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.builder.Rails.Rail;
import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityLayout;
import io.github.trentmkelly.abandonedcities.planner.FakeNether;
import io.github.trentmkelly.abandonedcities.planner.FakeTerrain;
import io.github.trentmkelly.abandonedcities.planner.Highway;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.NetherTerrain;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.Road;
import io.github.trentmkelly.abandonedcities.planner.Subway;
import io.github.trentmkelly.abandonedcities.planner.Terrain;
import io.github.trentmkelly.abandonedcities.planner.Town;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class WorldBuilderTest {

    record Place(Terrain terrain, Planner planner, List<City> cities) {

        static Place of(long seed) {
            return of(Realm.OVERWORLD, seed);
        }

        static Place of(Realm realm, long seed) {
            boolean nether = realm == Realm.NETHER;
            Terrain terrain = nether ? new NetherTerrain(seed) : new FakeTerrain(seed);
            Planner planner = new Planner(seed, terrain, nether ? WorldOptions.forNether(2400, 420) : WorldOptions.DEFAULT, Catalog.of(realm));
            if (nether) {
                return new Place(terrain, planner, planner.citiesIn(-3000, -3000, 3000, 3000));
            }
            return new Place(terrain, planner, planner.citiesIn(-5000, -5000, 5000, 5000));
        }

        TestWorld build(int x, int z, int radius) {
            return build(x, z, radius, false);
        }

        TestWorld build(int x, int z, int radius, boolean intact) {
            return new TestWorld(terrain, new WorldBuilder(7, planner, terrain.seaLevel()), x, z, radius, intact);
        }

        TestWorld build(int x, int z, int radius, int damage) {
            return new TestWorld(terrain, new WorldBuilder(7, planner, terrain.seaLevel()), x, z, radius, new Mood(damage, false));
        }

        Site site(City city, int damage) {
            return new WorldBuilder(7, planner, terrain.seaLevel()).site(city, damage);
        }

        Site site(City city) {
            return site(city, false);
        }

        Site site(City city, boolean intact) {
            return new Site(7, planner.layout(city), Palette.all(planner.realm()).get(city.identity().material().id()),
                    Palette.worn(planner.realm()), Design.all(planner.realm()), intact ? Mood.WHOLE : Mood.RUINED);
        }

        Site site(Town town, boolean intact) {
            return new Site(7, planner.layout(town), Palette.all(planner.realm()).get(town.place().identity().material().id()),
                    Palette.worn(planner.realm()), Design.all(planner.realm()), intact || town.isInhabited() ? Mood.WHOLE : Mood.RUINED);
        }
    }

    @Test
    void chunksDoNotDependOnOrder() {
        City city = Place.of(1).cities.getFirst();
        // Chunks are built in parallel, so two fresh worlds never see the same order
        assertEquals(Place.of(1).build(city.x(), city.z(), 5).hash(), Place.of(1).build(city.x(), city.z(), 5).hash());
    }

    @Test
    void chunksOfTheNetherDoNotDependOnOrder() {
        City city = Place.of(Realm.NETHER, 1).cities.getFirst();
        assertEquals(Place.of(Realm.NETHER, 1).build(city.x(), city.z(), 6).hash(), Place.of(Realm.NETHER, 1).build(city.x(), city.z(), 6).hash());
    }

    @Test
    void mostBuildingsCanBeExplored() {
        explore(Realm.OVERWORLD, false);
    }

    @Test
    void mostBuildingsInTheNetherCanBeExplored() {
        explore(Realm.NETHER, false);
        explore(Realm.NETHER, true);
    }

    /** Fences and front doors are only complete in a city without damage, so nothing else would notice one in the way. */
    @Test
    void mostIntactBuildingsCanBeExplored() {
        explore(Realm.OVERWORLD, true);
    }

    private static void explore(Realm realm, boolean intact) {
        int buildings = 0;
        int entered = 0;
        int climbed = 0;
        int floor = 0;
        int walked = 0;
        for (long seed = 1; seed <= 3; seed++) {
            Place place = Place.of(realm, seed);
            for (City city : place.cities) {
                TestWorld world = place.build(city.x(), city.z(), 5, intact);
                Site site = place.site(city, intact);
                Map<Integer, Integer> starts = world.standingPlaces(city.x(), city.z(), 12, site.ground.halves(city.x(), city.z()));
                // Streets often join outside of the small area built here, and nobody can cut through whole fences
                for (int x = world.minX; intact && x < world.minX + world.size; x += 4) {
                    for (int z = world.minZ; z < world.minZ + world.size; z += 4) {
                        if (site.layout.lots().roadAt(x, z) != null) {
                            starts.putAll(world.standingPlaces(x, z, 0, site.ground.halves(x, z)));
                        }
                    }
                }
                Set<Long> reached = world.walk(starts);
                assertTrue(reached.size() > 1000, city.identity().name() + ": only got to " + reached.size() + " places");
                for (Lot lot : site.layout.lots().lots()) {
                    Building building = site.building(lot);
                    if (building == null || building.isRuined() || !world.contains(lot.minX() - 8, lot.minZ() - 8) || !world.contains(lot.maxX() + 8, lot.maxZ() + 8)) {
                        continue;
                    }
                    buildings++;
                    entered += isReached(building, reached, 0) ? 1 : 0;
                    climbed += isReached(building, reached, building.storeys() - 1) ? 1 : 0;
                    for (int storey = 0; storey < building.storeys(); storey++) {
                        int feet = building.floorOf(storey) * 2;
                        for (int x = lot.minX(); x <= lot.maxX(); x++) {
                            for (int z = lot.minZ(); z <= lot.maxZ(); z++) {
                                if (building.stands(x, feet, z, storey) && world.stands(x, feet, z) && world.clear(x, z, feet, 4)) {
                                    floor++;
                                    walked += reached.contains(TestWorld.key(x, feet, z)) ? 1 : 0;
                                }
                            }
                        }
                    }
                }
            }
        }
        System.out.printf("Of %d buildings, %d can be entered and %d climbed to the top floor%n", buildings, entered, climbed);
        System.out.printf("%.1f%% of their floors can be walked on%n", 100.0 * walked / floor);
        assertTrue(!intact || walked > floor * 0.97, walked + " of " + floor + " blocks of floor can be reached, so some rooms have no door");
        assertTrue(entered > buildings * 0.95, entered + " of " + buildings + " can be entered");
        assertTrue(climbed > buildings * 0.93, climbed + " of " + buildings + " can be climbed");
    }

    static boolean isReached(Building building, Set<Long> reached, int storey) {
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

    @Test
    void landmarksCanBeEnteredFromTheStreet() {
        enterLandmarks(Realm.OVERWORLD);
    }

    @Test
    void landmarksInTheNetherCanBeEntered() {
        enterLandmarks(Realm.NETHER);
    }

    private static void enterLandmarks(Realm realm) {
        int landmarks = 0;
        int whole = 0;
        List<String> closed = new ArrayList<>();
        for (long seed = 1; seed <= 3; seed++) {
            Place place = Place.of(realm, seed);
            for (City city : place.cities) {
                Site site = place.site(city);
                for (Lot lot : site.layout.lots().lots()) {
                    if (lot.landmark() < 0) {
                        continue;
                    }
                    landmarks++;
                    if (!(site.structure(lot) instanceof Designed building)) {
                        continue;
                    }
                    whole++;
                    int[] street = building.street();
                    TestWorld world = place.build(street[0], street[1], 2);
                    Set<Long> reached = world.walk(world.standingPlaces(street[0], street[1], 1, site.ground.halves(street[0], street[1])));
                    int[] door = building.door();
                    boolean open = false;
                    for (int feet = building.floor() * 2 - 1; feet <= building.floor() * 2 + 2; feet++) {
                        for (int side = -2; side <= 2; side++) {
                            open |= reached.contains(TestWorld.key(door[0] + side, feet, door[1])) || reached.contains(TestWorld.key(door[0], feet, door[1] + side));
                        }
                    }
                    if (!open) {
                        closed.add(building.design.id + " in " + city.identity().name() + " at " + door[0] + " " + building.floor() + " " + door[1]);
                    }
                }
            }
        }
        System.out.printf("Of %d landmarks, %d have a design and %d of those cannot be entered: %s%n", landmarks, whole, closed.size(), closed);
        assertTrue(whole > 0 && closed.size() <= whole * 0.05, closed + " cannot be entered");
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

    /** True if there is a way back up to the street from every platform. */
    private static boolean canReturn(TestWorld world, Site site, Subway.Station station) {
        Set<Long> street = new HashSet<>();
        world.standingPlaces(station.x(), station.z(), 14, site.ground.halves(station.x(), station.z())).forEach((column, feet) ->
                street.add(TestWorld.key(world.minX + column % world.size, feet, world.minZ + column / world.size)));
        return site.subway.platforms(station).stream().allMatch(platform -> {
            Set<Long> reached = world.walk(world.standingPlaces(platform[0], platform[1], 7, platform[2] * 2));
            return reached.stream().anyMatch(street::contains);
        });
    }

    @Test
    void platformsCanBeReachedFromTheStreet() {
        reachPlatforms(Realm.OVERWORLD, 20);
    }

    @Test
    void platformsInTheNetherCanBeReached() {
        reachPlatforms(Realm.NETHER, 10);
    }

    /** However little is left above, whoever finds the way down can still ride. */
    @Test
    void platformsBelowRubbleCanBeReached() {
        reachPlatforms(Realm.OVERWORLD, 20, Mood.RUBBLE);
    }

    @Test
    void platformsBelowShatteredCitiesCanBeReached() {
        reachPlatforms(Realm.OVERWORLD, 20, Mood.SHATTERED);
    }

    @Test
    void platformsBelowRubbleInTheNetherCanBeReached() {
        reachPlatforms(Realm.NETHER, 10, Mood.RUBBLE);
    }

    private static void reachPlatforms(Realm realm, int least) {
        reachPlatforms(realm, least, Mood.RUINED);
    }

    private static void reachPlatforms(Realm realm, int least, int damage) {
        int stations = 0;
        int reachable = 0;
        for (long seed = 1; seed <= 3; seed++) {
            Place place = Place.of(realm, seed);
            for (City city : place.cities) {
                CityLayout layout = place.planner.layout(city);
                Site site = place.site(city, damage);
                for (Subway.Station station : layout.subway().stations().stream().limit(7).toList()) {
                    TestWorld world = place.build(station.x(), station.z(), 3, damage);
                    Set<Long> reached = world.walk(world.standingPlaces(station.x(), station.z(), 14, site.ground.halves(station.x(), station.z())));
                    stations++;
                    reachable += isReached(site, reached, station) && canReturn(world, site, station) ? 1 : 0;
                }
            }
        }
        System.out.printf("%d of %d stations can be reached%n", reachable, stations);
        assertTrue(stations > least, "Only " + stations + " stations to test with");
        assertTrue(reachable > stations * 0.9, reachable + " of " + stations + " can be reached");
    }

    /** Some land is far wilder than any plan could know. Seen in a windswept savanna, where slices of a mountain stood between the houses. */
    @Test
    void peaksNobodyExpectedAreGone() {
        Place calm = Place.of(1);
        Terrain wild = new Terrain() {
            @Override
            public double height(int x, int z) {
                return calm.terrain.height(x, z) + (Math.floorMod(x, 40) < 20 || Math.floorMod(z, 40) < 20 ? 90 : 0);
            }

            @Override
            public double temperature(int x, int z) {
                return calm.terrain.temperature(x, z);
            }

            @Override
            public double moisture(int x, int z) {
                return calm.terrain.moisture(x, z);
            }

            @Override
            public int seaLevel() {
                return calm.terrain.seaLevel();
            }
        };
        int columns = 0;
        for (City city : calm.cities) {
            Site site = calm.site(city);
            TestWorld world = new Place(wild, calm.planner, calm.cities).build(city.x(), city.z(), 6);
            for (int x = world.minX; x < world.minX + world.size; x++) {
                for (int z = world.minZ; z < world.minZ + world.size; z++) {
                    // Walls of ordinary buildings may be of plain stone themselves
                    Lot lot = site.layout.lots().lotAt(x, z);
                    boolean walls = lot != null && site.layout.lots().isBuilt(x, z) && site.structure(lot) instanceof Building;
                    if (!walls && site.ground.influence(x + 0.5, z + 0.5) >= 1) {
                        int y = (int) calm.terrain.height(x, z) + 60;
                        assertTrue(!world.at(x, y, z).equals("stone"), city.identity().name() + ": a mountain is left at " + x + " " + y + " " + z);
                        columns++;
                    }
                }
            }
        }
        assertTrue(columns > 100000, "Only looked at " + columns + " columns");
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
        // A specialty building next door may add its own
        assertTrue(loot.containsAll(Set.of("home", "shop", "office", "warehouse")), "Ordinary buildings only have " + loot);
        for (List<Design> designs : Design.all(Realm.OVERWORLD).values()) {
            designs.forEach(design -> loot.addAll(design.loot()));
        }
        assertEquals(Set.of("home", "shop", "office", "warehouse", "medical", "armory", "tools", "books", "kitchen", "treasure"), loot);
    }

    /** Some of the towers on the ceiling have a shaft that comes down to the ground. */
    @Test
    void hangingTowersCanBeClimbed() {
        int cities = 0;
        for (long seed = 1; seed <= 3; seed++) {
            Place place = Place.of(Realm.NETHER, seed);
            for (City city : place.cities) {
                if (!city.identity().has("hanging_city") || cities >= 5) {
                    continue;
                }
                cities++;
                TestWorld world = place.build(city.x(), city.z(), 9);
                Site site = place.site(city);
                Map<Integer, Integer> starts = new HashMap<>();
                for (int x = world.minX; x < world.minX + world.size; x += 6) {
                    for (int z = world.minZ; z < world.minZ + world.size; z += 6) {
                        if (site.layout.lots().roadAt(x, z) != null) {
                            starts.putAll(world.standingPlaces(x, z, 0, site.ground.halves(x, z)));
                        }
                    }
                }
                Set<Long> reached = world.walk(starts);
                int high = 0;
                for (int x = world.minX; x < world.minX + world.size; x++) {
                    for (int z = world.minZ; z < world.minZ + world.size; z++) {
                        Lot lot = site.layout.lots().lotAt(x, z);
                        Structure below = site.layout.lots().isBuilt(x, z) ? site.structure(lot) : null;
                        int least = Math.max(below == null ? 0 : below.top() + 2, site.ground.halves(x, z) / 2 + 20);
                        for (int y = least; y < 120 && lot != null && lot.use() != Lot.Use.PARK && lot.use() != Lot.Use.PLAZA; y++) {
                            high += reached.contains(TestWorld.key(x, y * 2, z)) ? 1 : 0;
                        }
                    }
                }
                assertTrue(high > 150, city.identity().name() + ": only " + high + " places in hanging towers can be reached");
            }
        }
        assertTrue(cities > 2, "Only " + cities + " cities to test with");
    }

    /** Between bedrock below and above, and without anything that has no business down there. */
    @Test
    void netherCitiesKeepToTheNether() {
        Pattern foreign = Pattern.compile("^(water|dirt|grass_block|stone|cobblestone|stone_bricks|short_grass|oak_.*|spruce_.*|birch_.*|sand|vine|leaf_litter|moss.*|lantern|sea_lantern)$");
        FakeNether nether = new FakeNether(7);
        Set<String> drawn = new HashSet<>();
        Design.all(Realm.NETHER).values().forEach(designs -> designs.forEach(design -> design.names(0).forEach(block -> drawn.add(Skin.nameOf(block)))));
        for (long seed = 1; seed <= 2; seed++) {
            Place place = Place.of(Realm.NETHER, seed);
            for (City city : place.cities) {
                TestWorld world = place.build(city.x(), city.z(), 14);
                for (int x = world.minX; x < world.minX + world.size; x++) {
                    for (int z = world.minZ; z < world.minZ + world.size; z++) {
                        assertEquals("bedrock", world.at(x, 0, z), city.identity().name());
                        for (int y = 123; y < 140; y++) {
                            assertEquals(nether.blockAt(nether.caveAt(x, z), y), y > 127 ? "bedrock" : world.at(x, y, z), city.identity().name() + " at " + x + " " + y + " " + z);
                        }
                    }
                }
                for (String block : world.names()) {
                    String name = Skin.nameOf(block);
                    assertTrue(!foreign.matcher(name).find() || drawn.contains(name), city.identity().name() + ": " + block);
                }
            }
        }
    }

    /** Sides a rail leads to, as steps in x and z, and how much higher the rail there is. */
    private static List<int[]> ends(Rail rail) {
        String shape = rail.shape();
        boolean climbs = shape.startsWith("ascending_");
        String up = climbs ? shape.substring(10) : "";
        List<String> sides = !climbs ? List.of(shape.split("_")) : List.of(up, Map.of("north", "south", "south", "north", "east", "west", "west", "east").get(up));
        return sides.stream().map(side -> {
            int rise = side.equals(up) ? 1 : 0;
            return switch (side) {
                case "north" -> new int[]{0, -1, rise};
                case "south" -> new int[]{0, 1, rise};
                case "east" -> new int[]{1, 0, rise};
                default -> new int[]{-1, 0, rise};
            };
        }).toList();
    }

    /** True if a cart leaving the first rail ends up on the second. */
    private static boolean leadsTo(Rail a, Rail b) {
        return ends(a).stream().anyMatch(end -> {
            boolean level = b.y() == a.y() + end[2] || end[2] == 0 && b.y() == a.y() - 1 && b.shape().startsWith("ascending_");
            return b.x() == a.x() + end[0] && b.z() == a.z() + end[1] && level;
        });
    }

    @Test
    void everySubwayLineIsAnUnbrokenLoop() {
        int loops = 0;
        int wet = 0;
        for (long seed = 1; seed <= 8; seed++) {
            Place place = Place.of(seed);
            for (City city : place.cities) {
                Map<Long, Rail> taken = new HashMap<>();
                Site site = place.site(city);
                for (List<Rail> loop : site.subway.loops()) {
                    loops++;
                    int coasting = 0;
                    for (int i = 0; i < loop.size() * 2; i++) {
                        Rail rail = loop.get(i % loop.size());
                        Rail next = loop.get((i + 1) % loop.size());
                        assertTrue(leadsTo(rail, next) && leadsTo(next, rail), city.identity().name() + ": " + rail + " does not meet " + next);
                        coasting = rail.type() == Rails.Type.POWERED ? 0 : coasting + 1;
                        wet += site.subway.isWet(rail.y()) ? 1 : 0;
                        assertTrue(coasting <= (site.subway.isWet(rail.y()) && site.subway.isWet(loop.get((i + loop.size() - 5) % loop.size()).y()) ? 4 : 12), city.identity().name() + ": no power for " + coasting + " blocks at " + rail);
                    }
                    for (Rail rail : loop) {
                        for (int dy = -4; dy <= 4; dy++) {
                            Rail other = taken.get(TestWorld.key(rail.x(), rail.y() + dy, rail.z()));
                            assertTrue(other == null, city.identity().name() + ": " + rail + " runs into " + other);
                        }
                    }
                    loop.forEach(rail -> taken.put(TestWorld.key(rail.x(), rail.y(), rail.z()), rail));
                }
            }
        }
        System.out.println(loops + " subway loops checked");
        assertTrue(wet > 100, "Only " + wet + " flooded rails to test with");
        assertTrue(loops > 15, "Only " + loops + " loops to test with");
    }

    @Test
    void railsAreBuiltWithRoomToRide() {
        Place place = Place.of(1);
        int checked = 0;
        for (City city : place.cities) {
            for (List<Rail> loop : place.site(city).subway.loops()) {
                // The far end, the middle, and somewhere in between
                for (int i : new int[]{0, loop.size() / 4, loop.size() / 2}) {
                    TestWorld world = place.build(loop.get(i).x(), loop.get(i).z(), 2);
                    for (Rail rail : loop) {
                        if (world.contains(rail.x(), rail.z())) {
                            String at = city.identity().name() + ": " + rail;
                            String block = world.at(rail.x(), rail.y(), rail.z());
                            assertTrue(block.equals(rail.block(false)) || block.equals(rail.block(true)), at + " is " + block);
                            assertTrue(Decay.isFloor(world.at(rail.x(), rail.y() - 1, rail.z())), at + " has nothing under it");
                            for (int y = rail.y() + 1; y <= rail.y() + 2; y++) {
                                assertTrue(TestWorld.passable(world.at(rail.x(), y, rail.z())), at + " is blocked by " + world.at(rail.x(), y, rail.z()));
                            }
                            checked++;
                        }
                    }
                }
            }
        }
        assertTrue(checked > 1000, "Only " + checked + " rails to test with");
    }

    @Test
    void highwaysAreNeverSteep() {
        int highways = 0;
        for (long seed = 1; seed <= 4; seed++) {
            Place place = Place.of(seed);
            for (City city : place.cities) {
                for (Highway highway : place.planner.highwaysOf(city)) {
                    RoadBuilder builder = RoadBuilder.highway(7, place.terrain.seaLevel(), place.planner, highway, Mood.RUINED, null);
                    double[] y = builder.heights();
                    List<Road.Point> points = highway.road().points();
                    for (int i = builder.firstPoint() + 1; i <= builder.lastPoint(); i++) {
                        double length = Math.hypot(points.get(i).x() - points.get(i - 1).x(), points.get(i).z() - points.get(i - 1).z());
                        double rise = Math.abs(y[i] - y[i - 1]);
                        assertTrue(rise <= length * Road.MAX_GRADE + 0.3, highway.from().identity().name() + " to " + highway.to().identity().name()
                                + ": climbs " + rise + " in " + length + " blocks at " + points.get(i));
                    }
                    highways++;
                }
            }
        }
        assertTrue(highways > 20, "Only " + highways + " highways to test with");
    }

    @Test
    void intactCitiesShowNoDamage() {
        Pattern time = Pattern.compile("cobweb|moss_carpet|leaf_litter");
        Pattern damage = Pattern.compile("cracked|mossy|coarse_dirt|concrete_powder|coal_block|^vine|^snow\\[|dead_bush");
        // Whatever a design was drawn with belongs to it
        Set<String> drawn = new HashSet<>();
        Design.all(Realm.OVERWORLD).values().forEach(designs -> designs.forEach(design -> design.names(0).forEach(block -> drawn.add(Skin.nameOf(block)))));
        for (long seed = 1; seed <= 3; seed++) {
            Place place = Place.of(seed);
            for (City city : place.cities) {
                for (String block : place.build(city.x(), city.z(), 5, true).names()) {
                    assertTrue(!time.matcher(block).find(), city.identity().name() + ": " + block);
                    assertTrue(!damage.matcher(block).find() || drawn.contains(Skin.nameOf(block)), city.identity().name() + ": " + block);
                }
            }
        }
    }

    @Test
    void damageDoesNotMoveBuildings() {
        Place place = Place.of(2);
        for (City city : place.cities) {
            if (city.identity().has("flood")) {
                // The land itself sank
                continue;
            }
            Site ruined = place.site(city);
            Site intact = place.site(city, true);
            for (Lot lot : ruined.layout.lots().lots()) {
                Structure before = intact.structure(lot);
                assertTrue(before == null || !before.isRuined());
                assertEquals(before == null ? 0 : before.floor(), before == null ? 0 : ruined.structure(lot).floor());
            }
        }
    }

    @Test
    void nothingLiesOnCarpetOrSnow() {
        int found = 0;
        for (long seed = 1; seed <= 4; seed++) {
            Place place = Place.of(seed);
            for (City city : place.cities) {
                if (List.of("overgrown", "freeze").contains(city.identity().ending().id())) {
                    TestWorld world = place.build(city.x(), city.z(), 4);
                    for (int x = world.minX; x < world.minX + world.size; x++) {
                        for (int z = world.minZ; z < world.minZ + world.size; z++) {
                            for (int y = 40; y < 300; y++) {
                                String block = world.at(x, y, z);
                                if (block.equals("moss_carpet") || block.startsWith("snow[")) {
                                    found++;
                                    assertTrue(Decay.isFloor(world.at(x, y - 1, z)), block + " on " + world.at(x, y - 1, z) + " at " + x + " " + y + " " + z);
                                }
                            }
                        }
                    }
                }
            }
        }
        assertTrue(found > 1000, "Only " + found + " to test with");
    }

    /** The planner only knows roughly how high the land is, so real worlds have ponds and caves it never heard of. */
    @Test
    void surprisesInTheLandAreFilledIn() {
        Place place = Place.of(1);
        int pits = 0;
        for (City city : place.cities) {
            Terrain pitted = new Terrain() {
                @Override
                public double height(int x, int z) {
                    double height = place.terrain.height(x, z);
                    boolean pit = Math.hypot(Math.floorMod(x, 48) - 24, Math.floorMod(z, 48) - 24) < 6;
                    return pit && height > seaLevel() + 8 ? seaLevel() - 6 : height;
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
                    return place.terrain.seaLevel();
                }
            };
            Site site = place.site(city);
            TestWorld world = new TestWorld(pitted, new WorldBuilder(7, place.planner, pitted.seaLevel()), city.x(), city.z(), 24, false);
            for (int x = world.minX + 24; x < world.minX + world.size; x += 48) {
                for (int z = world.minZ + 24; z < world.minZ + world.size; z += 48) {
                    int px = Math.floorDiv(x, 48) * 48 + 24;
                    int pz = Math.floorDiv(z, 48) * 48 + 24;
                    boolean pit = pitted.height(px, pz) < pitted.seaLevel() && place.terrain.height(px, pz) > pitted.seaLevel() + 8;
                    if (pit && world.contains(px, pz) && site.ground.influence(px, pz) == 1) {
                        pits++;
                        int least = (int) Math.min(site.ground.level(px, pz), place.terrain.height(px, pz)) - 6;
                        boolean solid = false;
                        for (int y = least; y < least + 30; y++) {
                            solid |= !TestWorld.passable(world.at(px, y, pz));
                        }
                        assertTrue(solid, city.identity().name() + ": there is a pit at " + px + ", " + pz);
                    }
                }
            }
        }
        System.out.println(pits + " pits filled in");
        assertTrue(pits > 100, "Only " + pits + " pits to test with");
    }
}
