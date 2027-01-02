package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.BrokenCity;
import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.FakeEnd;
import io.github.trentmkelly.abandonedcities.planner.FakeTerrain;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.SunkenCity;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class BrokenTest {

    private static final Mood WHOLE = new Mood(Mood.WHOLE, false);
    private static final Mood BROKEN = new Mood(Mood.RUINED, false);
    /** A chest is close enough to open from this far away. */
    private static final int ARM = 3;
    /** In chunks, enough for the whole city. */
    private static final int ALL = BrokenCity.REACH / 16;

    private record Place(FakeEnd land, Planner planner, WorldBuilder builder, BrokenCity city) {

        static Place of(long seed) {
            FakeEnd land = new FakeEnd(seed);
            Planner planner = new Planner(seed, land, WorldOptions.forEnd(WorldOptions.END_SPACING), Catalog.of(Realm.END));
            BrokenCity city = planner.brokenTouching(-7000, -7000, 7000, 7000).getFirst();
            return new Place(land, planner, new WorldBuilder(seed, planner, 0), city);
        }

        BrokenLayout layout() {
            return builder.broken(city).layout;
        }

        TestWorld build(int x, int z, int radius, Mood mood) {
            return new TestWorld(land, builder, x, z, radius, mood);
        }
    }

    @Test
    void keepAwayFromTheMiddleAndFromEachOther() {
        FakeEnd land = new FakeEnd(1);
        for (int spacing : new int[]{2500, WorldOptions.END_SPACING}) {
            Planner planner = new Planner(1, land, WorldOptions.forEnd(spacing), Catalog.of(Realm.END));
            int reach = spacing * 2;
            List<BrokenCity> cities = planner.brokenTouching(-reach, -reach, reach, reach);
            System.out.println(cities.size() + " broken cities with spacing " + spacing);
            assertTrue(cities.size() >= 9, "Only " + cities);
            for (BrokenCity city : cities) {
                assertTrue(Math.hypot(city.x(), city.z()) >= 1500, city + " is too close to the dragon");
                assertTrue(cities.stream().allMatch(other -> other == city || Math.max(Math.abs(other.x() - city.x()), Math.abs(other.z() - city.z())) > BrokenCity.REACH * 2));
                assertEquals(List.of(city), planner.brokenTouching(city.x(), city.z(), city.x(), city.z()));
            }
        }
    }

    @Test
    void theyDoNotDependOnOrder() {
        Place one = Place.of(3);
        Place two = Place.of(3);
        BrokenLayout layout = one.layout();
        two.build(layout.x - 64, layout.z, 2, WHOLE);
        two.build(layout.x + 64, layout.z, 2, BROKEN);
        assertEquals(one.build(layout.x, layout.z, 4, BROKEN).hash(), two.build(layout.x, layout.z, 4, BROKEN).hash());
        assertEquals(one.build(layout.x, layout.z, 3, WHOLE).hash(), two.build(layout.x, layout.z, 3, WHOLE).hash());
    }

    /** Going from one state to the next block by block ends up where a new chunk would have begun. */
    @Test
    void mendingLeadsToTheSameCity() {
        Place place = Place.of(2);
        BrokenSite site = place.builder.broken(place.city);
        BrokenLayout layout = site.layout;
        int changes = 0;
        for (int dx = -4; dx <= 4; dx++) {
            for (int dz = -4; dz <= 4; dz++) {
                int chunkX = (layout.x >> 4) + dx;
                int chunkZ = (layout.z >> 4) + dz;
                Map<List<Integer>, String> world = new HashMap<>();
                int now = 0;
                for (int part : new int[]{1, 2, 0}) {
                    int next = now | 1 << part;
                    int before = changes;
                    site.compare(chunkX, chunkZ, now, next, change -> {
                        List<Integer> at = List.of(change.x(), change.y(), change.z());
                        assertEquals(world.getOrDefault(at, change.before()), change.before());
                        world.put(at, change.after());
                    });
                    changes = before + world.size();
                    now = next;
                }
                Sketch whole = site.whole(chunkX, chunkZ, BrokenSite.WHOLE);
                world.forEach((at, block) -> assertEquals(whole.at(at.get(0), at.get(1), at.get(2)), block));
            }
        }
        assertTrue(changes > 10000, "Only " + changes + " blocks were broken");
    }

    /** Chunks far away from a part do not have to be looked at when it is mended. */
    @Test
    void partsOnlyChangeWhatIsNear() {
        Place place = Place.of(4);
        BrokenSite site = place.builder.broken(place.city);
        BrokenLayout layout = site.layout;
        int flights = 0;
        int known = 0;
        int spared = 0;
        for (int dx = -ALL - 1; dx <= ALL + 1; dx += 3) {
            for (int dz = -ALL - 1; dz <= ALL + 1; dz += 3) {
                int chunkX = (layout.x >> 4) + dx;
                int chunkZ = (layout.z >> 4) + dz;
                int near = site.partsNear(chunkX, chunkZ);
                spared += BrokenSite.PARTS - Integer.bitCount(near);
                int others = BrokenSite.WHOLE & ~near;
                if (others != 0) {
                    site.compare(chunkX, chunkZ, 0, others, change -> assertEquals(null, change, "Parts " + others + " are not near " + chunkX + ", " + chunkZ));
                }
                for (BrokenSite.Flight flight : site.flights(chunkX, chunkZ, 0, near, 30)) {
                    flights++;
                    assertEquals(chunkX, flight.x() >> 4);
                    assertEquals(chunkZ, flight.z() >> 4);
                    int[] home = site.homeOf(flight.fromX(), flight.fromY(), flight.fromZ(), 0, near);
                    known += home != null && home[0] == flight.x() && home[1] == flight.y() && home[2] == flight.z() ? 1 : 0;
                    assertTrue(Math.hypot(flight.fromX() - flight.x(), flight.fromZ() - flight.z()) <= 32);
                }
            }
        }
        System.out.println(flights + " blocks fly home, " + spared + " parts spared");
        assertTrue(flights > 300, "Only " + flights + " blocks fly home");
        // The others come up from the void, or two pieces overlap
        assertTrue(known > flights * 0.5, "Only " + known + " of " + flights + " can be traced back");
        assertTrue(spared > 300, "Only " + spared);
    }

    @Test
    void plansHaveEverything() {
        Map<Span.Kind, Integer> kinds = new EnumMap<>(Span.Kind.class);
        for (long seed = 1; seed <= 8; seed++) {
            Place place = Place.of(seed);
            BrokenLayout layout = place.layout();
            layout.spans.forEach(span -> kinds.merge(span.kind, 1, Integer::sum));
            Map<String, Integer> types = new TreeMap<>();
            for (BrokenLot lot : layout.lots) {
                types.merge(lot.design.type, 1, Integer::sum);
                assertTrue(lot.bottom() > 0 && lot.top() < Sketch.HEIGHT, lot.design.id + " leaves the world");
                for (BrokenLot other : layout.lots) {
                    boolean apart = lot.minX >= other.minX + other.design.size || other.minX >= lot.minX + lot.design.size || lot.minZ >= other.minZ + other.design.size
                            || other.minZ >= lot.minZ + lot.design.size;
                    assertTrue(lot == other || apart || lot.hangs() != other.hangs(), lot.design.id + " and " + other.design.id);
                }
            }
            System.out.println(seed + ": " + layout.map.isles.size() + " islands, " + layout.spans.size() + " bridges, " + types);
            assertEquals(1, types.get("heart"));
            assertTrue(layout.spans.size() >= 2 && types.get("great") >= 5 && types.get("rim") >= 4 && types.get("dock") >= 1, "Only " + types);
            assertEquals(BrokenSite.PARTS, layout.lots.stream().filter(lot -> lot.secret() != null).count(), "Crystals in seed " + seed);
            for (int number = 0; number < BrokenSite.PARTS; number++) {
                assertTrue(hasSocket(layout.heart, number), "No socket " + number);
            }
        }
        System.out.println(kinds);
        assertEquals(Span.Kind.values().length, kinds.size(), "Only " + kinds);
    }

    private static boolean hasSocket(BrokenLot heart, int number) {
        return heart.design.names(0).contains(Design.SOCKET + number);
    }

    /** Every island and every house of a whole city can be reached on foot. */
    @Test
    void wholeCitiesCanBeWalked() {
        for (long seed : new long[]{1, 6}) {
            Place place = Place.of(seed);
            BrokenLayout layout = place.layout();
            TestWorld world = place.build(place.city.x(), place.city.z(), ALL, WHOLE);
            Set<Long> reached = walk(world, layout);
            List<String> missed = new ArrayList<>();
            for (Span span : layout.spans) {
                for (double u : new double[]{-4, span.length / 2, span.length + 4}) {
                    if (!isNear(reached, span.x(u), span.way(u), span.z(u), 2)) {
                        missed.add(span.kind + " at " + (int) u + " of " + (int) span.length);
                    }
                }
            }
            int houses = 0;
            for (BrokenLot lot : layout.lots) {
                int[] door = lot.hangs() ? new int[]{lot.middleX(), lot.middleZ()} : lot.doorstep();
                int feet = lot.hangs() ? (lot.ground + 1) * 2 : lot.ground * 2 + 2;
                if (!isNear(reached, door[0], feet, door[1], lot.hangs() ? 5 : 1)) {
                    missed.add(lot.design.id + " at " + door[0] + ", " + lot.ground + ", " + door[1]);
                }
                houses++;
            }
            System.out.println("Seed " + seed + ": missed " + missed + " of " + houses + " houses");
            assertTrue(missed.size() <= houses / 40, "Out of reach: " + missed);
        }
    }

    /** However much is gone, there is always a way from where they landed to the needle, and from there to all three crystals. */
    @Test
    void whatIsLeftCanBeMended() {
        for (long seed : new long[]{2, 5}) {
            Place place = Place.of(seed);
            BrokenLayout layout = place.layout();
            TestWorld world = place.build(place.city.x(), place.city.z(), ALL, BROKEN);
            Set<Long> reached = walk(world, layout);
            if (layout.landing != null) {
                assertTrue(isNear(reached, layout.landing.x() + 15, layout.landing.y() * 2 + 2, layout.landing.z(), 4), "No way from the landing in seed " + seed);
            }
            for (BrokenLot lot : layout.lots) {
                if (lot.secret() != null) {
                    int[] at = lot.secret();
                    assertTrue(world.at(at[0], at[1], at[2]).startsWith("chest"), "The crystal in " + lot.design.id + " is gone");
                    assertTrue(isNear(reached, at[0], at[1] * 2, at[2], ARM), "No way to the crystal in " + lot.design.id + " of seed " + seed + " at " + List.of(at[0], at[1], at[2]));
                }
            }
            for (int x = layout.heart.minX; x < layout.heart.minX + layout.heart.design.size; x++) {
                for (int z = layout.heart.minZ; z < layout.heart.minZ + layout.heart.design.size; z++) {
                    for (int y = layout.heart.bottom(); y < layout.heart.top(); y++) {
                        if (layout.heart.socketAt(x, y, z) >= 0) {
                            assertTrue(world.at(x, y, z).contains("crystal_socket[filled=false]"));
                            assertTrue(isNear(reached, x, y * 2, z, ARM), "No way to socket " + layout.heart.socketAt(x, y, z));
                        }
                    }
                }
            }
            assertTrue(world.loot.contains("end/crystal"));
        }
    }

    private static Set<Long> walk(TestWorld world, BrokenLayout layout) {
        int[] door = layout.heart.doorstep();
        Map<Integer, Integer> starts = world.standingPlaces(door[0], door[1], 1, layout.heart.ground * 2 + 2);
        assertFalse(starts.isEmpty(), "Nowhere to stand in front of the needle");
        return world.walk(starts);
    }

    private static boolean isNear(Set<Long> reached, double x, int feet, double z, int reach) {
        for (int dx = -reach; dx <= reach; dx++) {
            for (int dz = -reach; dz <= reach; dz++) {
                for (int up = -4; up <= 4; up++) {
                    if (reached.contains(TestWorld.key((int) Math.floor(x) + dx, feet + up, (int) Math.floor(z) + dz))) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** What a careful visitor recognises only works if it is there as often as it should be. */
    @Test
    void cluesAreWhereTheyBelong() {
        List<Design> all = Design.in(List.of("end/")).values().stream().flatMap(List::stream).toList();
        List<String> texts = all.stream().filter(design -> design.names(0).stream().anyMatch(block -> block.contains("_sign"))).map(design -> design.id).toList();
        assertEquals(List.of(), texts, "Nobody may explain anything");
        assertEquals(List.of("the_needle"), all.stream().filter(design -> design.names(0).stream().anyMatch(block -> block.startsWith(Design.SOCKET))).map(design -> design.id).toList());
        assertTrue(all.stream().filter(design -> design.type.startsWith("home_first")).noneMatch(design -> design.names(0).contains("tinted_glass")));
        assertTrue(all.stream().filter(design -> design.type.startsWith("home_third")).noneMatch(design -> design.names(0).stream().anyMatch(block -> block.startsWith("water"))));
        assertTrue(all.stream().flatMap(design -> design.names(0).stream()).noneMatch(block -> block.contains("_bed[")), "Beds explode here");
    }

    /** What they took along fits what is missing below the sea, block for block. */
    @Test
    void theBiteFits() {
        int found = 0;
        for (long seed = 1; seed <= 12 && found < 3; seed++) {
            FakeTerrain sea = new FakeTerrain(seed);
            Planner planner = new Planner(seed, sea, WorldOptions.DEFAULT, Catalog.of(Realm.OVERWORLD));
            List<SunkenCity> cities = planner.sunkenTouching(-20000, -20000, 20000, 20000);
            if (cities.isEmpty()) {
                continue;
            }
            WorldBuilder builder = new WorldBuilder(seed, planner, 63);
            int[] bite = builder.sunken(cities.getFirst(), Mood.RUINED).bite();
            assertTrue(bite != null, "Nothing is missing from " + cities.getFirst());
            assertTrue(builder.sunken(cities.getFirst(), Mood.WHOLE).bite() == null);
            TestWorld below = new TestWorld(sea, builder, bite[0], bite[2], 1, BROKEN);
            Place place = Place.of(seed);
            BrokenLayout.Landing landing = place.layout().landing;
            TestWorld above = place.build(landing.x(), landing.z(), 1, WHOLE);
            int walls = 0;
            for (int dx = -13; dx <= 13; dx++) {
                for (int dy = -13; dy <= 13; dy++) {
                    for (int dz = -13; dz <= 13; dz++) {
                        if (SeaBed.contains(dx, dy, dz)) {
                            assertEquals("water", below.at(bite[0] + dx, bite[1] + dy, bite[2] + dz));
                            walls += dy > 1 && above.at(landing.x() + dx, landing.y() + dy, landing.z() + dz).contains("quartz") ? 1 : 0;
                        }
                    }
                }
            }
            System.out.println("Seed " + seed + ": " + walls + " blocks of a house were taken from " + bite[0] + ", " + bite[2]);
            assertTrue(walls > 40, "Only " + walls);
            found++;
        }
        assertTrue(found > 0);
    }
}
