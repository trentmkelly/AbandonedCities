package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.FakeTerrain;
import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Realm;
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
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class HiddenTest {

    private static final int[][] SIDES = {{1, 0, 0}, {-1, 0, 0}, {0, 0, 1}, {0, 0, -1}, {0, 1, 0}, {0, -1, 0}};
    /** A chest is close enough to open from this far away. */
    private static final int ARM = 3;

    private record Place(FakeTerrain terrain, Planner planner, WorldBuilder builder, HiddenCity city) {

        static Place of(long seed) {
            FakeTerrain terrain = new FakeTerrain(seed);
            Planner planner = new Planner(seed, terrain, WorldOptions.DEFAULT, Catalog.of(Realm.OVERWORLD));
            HiddenCity city = planner.hiddenTouching(-40000, -40000, 40000, 40000).getFirst();
            return new Place(terrain, planner, new WorldBuilder(7, planner, 63), city);
        }

        TestWorld build(int x, int z, int radius, Mood mood) {
            return new TestWorld(terrain, builder, x, z, radius, mood);
        }
    }

    @Test
    void lieBelowLandBesideACityWithASubway() {
        int found = 0;
        for (long seed = 1; seed <= 6; seed++) {
            FakeTerrain terrain = new FakeTerrain(seed);
            Planner planner = new Planner(seed, terrain, WorldOptions.DEFAULT, Catalog.of(Realm.OVERWORLD));
            for (HiddenCity city : planner.hiddenTouching(-40000, -40000, 40000, 40000)) {
                found++;
                for (int dx = -HiddenCity.REACH; dx <= HiddenCity.REACH; dx += 16) {
                    for (int dz = -HiddenCity.REACH; dz <= HiddenCity.REACH; dz += 16) {
                        assertTrue(Math.hypot(dx, dz) > HiddenCity.REACH || terrain.height(city.x() + dx, city.z() + dz) > HiddenCity.ROOF + 8, city + " shows");
                    }
                }
                City host = city.host();
                assertTrue(Math.hypot(host.x() - city.x(), host.z() - city.z()) > HiddenCity.REACH, city + " lies below its host");
                assertEquals(List.of(city), planner.hiddenTouching(city.x(), city.z(), city.x(), city.z()));
            }
            assertTrue(new Planner(seed, terrain, WorldOptions.DEFAULT.withHidden(0), Catalog.of(Realm.OVERWORLD)).hiddenTouching(-40000, -40000, 40000, 40000).isEmpty());
        }
        System.out.println(found + " hidden cities");
        assertTrue(found > 20);
    }

    @Test
    void theyDoNotDependOnOrder() {
        for (int[] at : new int[][]{{0, 0}, {120, 120}, {-180, 40}}) {
            Place one = Place.of(1);
            Place two = Place.of(1);
            two.build(two.city.x() - at[0], two.city.z(), 2, new Mood(Mood.WHOLE, true));
            assertEquals(one.build(one.city.x() + at[0], one.city.z() + at[1], 2, new Mood(Mood.RUINED, true)).hash(),
                    two.build(two.city.x() + at[0], two.city.z() + at[1], 2, new Mood(Mood.RUINED, true)).hash());
        }
    }

    @Test
    void buildingsKeepTheirDistance() {
        for (long seed = 1; seed <= 5; seed++) {
            Place place = Place.of(seed);
            for (Mood mood : List.of(new Mood(Mood.WHOLE, true), new Mood(Mood.RUINED, false), new Mood(Mood.RUBBLE, false), new Mood(Mood.BATTERED, true))) {
                HiddenSite site = place.builder.hidden(place.city, mood);
                List<HiddenLot> lots = site.lots();
                Map<String, Integer> kinds = new TreeMap<>();
                for (int i = 0; i < lots.size(); i++) {
                    HiddenLot lot = lots.get(i);
                    kinds.merge(lot.design.type, 1, Integer::sum);
                    assertTrue(lot.top() <= HiddenCity.ROOF, lot.design.id + " reaches out of the ground");
                    for (int k = 0; k < i; k++) {
                        HiddenLot other = lots.get(k);
                        boolean apart = lot.bottom() >= other.top() || other.bottom() >= lot.top();
                        assertFalse(!apart && lot.overlaps(other, 0), lot.design.id + " and " + other.design.id);
                    }
                }
                System.out.println(seed + " " + kinds);
                assertEquals(1, kinds.get("heart"));
                assertEquals(1, kinds.get("gate"));
                assertTrue(kinds.get("home") > 40 && kinds.get("hanging") >= 5 && kinds.get("great") >= 6 && kinds.get("work") >= 5, "Only " + kinds);
                for (int number = 0; number <= HiddenSite.DISTRICTS; number++) {
                    int[] socket = site.socket(number);
                    assertNotNull(socket, "No socket " + number);
                    assertEquals(number, site.socketAt(socket[0], socket[1], socket[2]));
                }
                // Whoever wants the whole city back can find everything it takes
                for (int district = 0; district < HiddenSite.DISTRICTS; district++) {
                    int here = district;
                    assertEquals(site.isLit(district) ? 0 : 1, lots.stream().filter(lot -> lot.secret() != null && lot.district == here).count(), "Crystals in district " + district);
                }
            }
        }
    }

    /** What a careful visitor recognises only works if it is there as often as it should be. */
    @Test
    void cluesAreWhereTheyBelong() {
        List<Design> all = Design.in(List.of("hidden/")).values().stream().flatMap(List::stream).toList();
        assertEquals(List.of("robe_house"), all.stream().filter(design -> design.names(0).stream().anyMatch(block -> block.matches("blue_(wool|carpet|banner|wall_banner).*"))).map(design -> design.id).toList());
        assertEquals(List.of("lantern_temple"), all.stream().filter(design -> design.names(0).stream().anyMatch(block -> block.startsWith(Design.SOCKET))).map(design -> design.id).toList());
        List<Design> old = Design.in(List.of("deep/")).values().stream().flatMap(List::stream).toList();
        assertEquals(7, old.stream().filter(design -> design.type.equals("heart")).flatMap(design -> design.names(0).stream()).filter(block -> block.startsWith(Design.SOCKET)).distinct().count());
    }

    /** From the ordinary station through the hatch to the hidden platform, along the rails, and out of them at the gate. */
    @Test
    void theLineLeadsThere() {
        for (long seed = 1; seed <= 4; seed++) {
            Place place = Place.of(seed);
            Mood mood = new Mood(Mood.RUINED, seed % 2 == 0);
            HiddenRail rail = place.builder.link(place.city, mood);
            assertNotNull(rail, "No line to " + place.city);
            int[] hatch = rail.hatch();
            if (hatch == null) {
                System.out.println("Seed " + seed + ": buried");
                continue;
            }
            TestWorld top = place.build(hatch[0], hatch[1], 4, mood);
            Set<Long> reached = top.walk(top.standingPlaces(hatch[0], hatch[1], 4, hatch[2] * 2 + 2));
            assertTrue(reached.stream().anyMatch(at -> feet(at) <= (rail.platform() + 1) * 2 + 1), "The hidden platform cannot be reached in seed " + seed);
            assertTrue(top.loot.contains("hidden/platform"));
            boolean chest = false;
            for (int x = hatch[0] - 40; x < hatch[0] + 40; x++) {
                for (int z = hatch[1] - 40; z < hatch[1] + 40; z++) {
                    chest |= top.at(x, rail.platform() + 1, z).startsWith("chest") && isInReach(top, reached, x, rail.platform() + 1, z);
                }
            }
            assertTrue(chest, "Nobody gets to the carts in seed " + seed);

            List<Rails.Rail> loop = rail.loop();
            Map<Long, Rails.Rail> places = new HashMap<>();
            for (Rails.Rail each : loop) {
                assertTrue(places.put(TestWorld.key(each.x(), 0, each.z()), each) == null, "The line crosses itself");
            }
            for (int i = 0; i < loop.size(); i++) {
                Rails.Rail a = loop.get(i);
                Rails.Rail b = loop.get((i + 1) % loop.size());
                assertEquals(1, Math.abs(a.x() - b.x()) + Math.abs(a.z() - b.z()), "Gap in the line at " + a);
                assertTrue(Math.abs(a.y() - b.y()) <= 1, "Step in the line at " + a);
            }
            // Every rail is still there, with room for whoever rides on it
            Map<Long, TestWorld> chunks = new HashMap<>();
            int walls = 0;
            for (Rails.Rail each : loop) {
                TestWorld chunk = chunks.computeIfAbsent(TestWorld.key(each.x() >> 4, 0, each.z() >> 4), k -> place.build(each.x(), each.z(), 0, mood));
                assertEquals(each.block(false), chunk.at(each.x(), each.y(), each.z()), "Rail in seed " + seed);
                walls += TestWorld.passable(chunk.at(each.x(), each.y() + 1, each.z())) ? 0 : 1;
                assertFalse(TestWorld.passable(chunk.at(each.x(), each.y() - 1, each.z())));
            }
            assertEquals(0, walls);
            System.out.printf("Seed %d: %d rails from %d%n", seed, loop.size(), rail.platform());
        }
    }

    @Test
    void ruinsAreSound() {
        explore(1, new Mood(Mood.RUINED, true));
    }

    @Test
    void oldRuinsAreSoundToo() {
        explore(2, new Mood(Mood.RUINED, false));
    }

    @Test
    void theWorstAreSoundAsWell() {
        explore(1, new Mood(Mood.RUBBLE, true));
        explore(3, new Mood(Mood.RUBBLE, false));
    }

    @Test
    void andThoseWithLittleDamage() {
        explore(2, new Mood(Mood.DESERTED, true));
        explore(4, new Mood(Mood.SHATTERED, false));
    }

    @Test
    void soAreIntactOnes() {
        explore(3, new Mood(Mood.WHOLE, true));
    }

    @Test
    void andForgottenOnes() {
        explore(4, new Mood(Mood.WHOLE, false));
    }

    private static int feet(long key) {
        return (int) (key & 0xfff) - 512;
    }

    private static boolean isInReach(TestWorld world, Set<Long> reached, int x, int y, int z) {
        for (int dx = -ARM; dx <= ARM; dx++) {
            for (int dz = -ARM; dz <= ARM; dz++) {
                for (int feet = y * 2 - 6; feet <= y * 2 + 5; feet++) {
                    if (dx * dx + dz * dz <= ARM * ARM && reached.contains(TestWorld.key(x + dx, feet, z + dz))) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** No water runs out, and whoever comes in by the gate can walk to every socket and nearly every chest. */
    private static void explore(long seed, Mood mood) {
        Place place = Place.of(seed);
        HiddenSite site = place.builder.hidden(place.city, mood);
        HiddenRail rail = place.builder.link(place.city, mood);
        TestWorld world = place.build(place.city.x(), place.city.z(), HiddenCity.REACH / 16 + 1, mood);
        int[] back = site.gate().back();
        Set<Long> reached = world.walk(world.standingPlaces(back[0] + back[2] * 3, back[1] + back[3] * 3, 2, site.gate().ground * 2 + 2));
        Map<String, Integer> wrong = new TreeMap<>();
        List<String> where = new ArrayList<>();
        Map<String, int[]> chests = new TreeMap<>();
        int light = 0;
        for (int x = world.minX; x < world.minX + world.size; x++) {
            for (int z = world.minZ; z < world.minZ + world.size; z++) {
                boolean cavern = site.hollow.column(x, z).t() < 1;
                for (int y = HiddenSite.BOTTOM; y < HiddenCity.ROOF; y++) {
                    String block = world.at(x, y, z);
                    if (block.equals("air") || block.startsWith("light[")) {
                        light += block.equals("air") ? 0 : 1;
                        for (int i = 0; i < 5 && cavern; i++) {
                            String beside = world.at(x + SIDES[i][0], y + SIDES[i][1], z + SIDES[i][2]);
                            if (beside.equals("water") || beside.contains("waterlogged=true") && !beside.contains("leaves")) {
                                HiddenLot lot = lotAt(site, x, y, z);
                                wrong.merge("leak in " + (lot == null ? "the open" : lot.design.id), 1, Integer::sum);
                                where.add("%s at %d,%d,%d".formatted(beside, x, y, z));
                                break;
                            }
                        }
                    } else if (block.startsWith("chest") && cavern | lotAt(site, x, y, z) != null) {
                        HiddenLot lot = lotAt(site, x, y, z);
                        String owner = lot == null ? "the open" : lot.design.id;
                        int[] count = chests.computeIfAbsent(owner, k -> new int[2]);
                        count[0]++;
                        if (!isInReach(world, reached, x, y, z)) {
                            count[1]++;
                            where.add("closed chest at %d,%d,%d in %s".formatted(x, y, z, owner));
                            // One vault lies behind a pool, and this walker does not dive
                            boolean dive = owner.equals("warm_baths");
                            wrong.merge((lot != null && lot.isSecret(x, y, z) && !dive ? "crystal out of reach in " : "closed chest in ") + owner, 1, Integer::sum);
                        }
                    }
                }
            }
        }
        for (int number = 0; number <= HiddenSite.DISTRICTS; number++) {
            int[] socket = site.socket(number);
            assertTrue(world.at(socket[0], socket[1], socket[2]).startsWith("abandonedcities:crystal_socket"), "Socket " + number + " is " + world.at(socket[0], socket[1], socket[2]));
            if (!isInReach(world, reached, socket[0], socket[1], socket[2])) {
                wrong.merge("socket out of reach: " + number, 1, Integer::sum);
            }
        }
        // Every building has a way in
        for (HiddenLot lot : site.lots()) {
            boolean entered = reached.stream().anyMatch(at -> lot.contains(x(at), z(at)) && feet(at) >= lot.ground * 2 && feet(at) <= lot.ground * 2 + 8);
            // A bridge to what hangs there may be gone as well
            if (!entered && site.ruin.damage(lot.minX + lot.design.size / 2, lot.minZ + lot.design.size / 2) < 0.3 && site.ruin.damage(lot.doorstep()[0], lot.doorstep()[1]) < 0.3) {
                wrong.merge("no way into " + lot.design.id, 1, Integer::sum);
            }
        }
        for (int[] well : site.wells()) {
            int y = place.terrain.height(well[0], well[1]) > 0 ? HiddenCity.ROOF : 0;
            while (y > -60 && !world.at(well[0], y, well[1]).equals("water")) {
                assertTrue(TestWorld.passable(world.at(well[0], y, well[1])), "The well ends at " + world.at(well[0], y, well[1]));
                y--;
            }
            assertTrue(world.at(well[0], y - 1, well[1]).equals("water"), "Too shallow to jump into");
        }
        int all = chests.values().stream().mapToInt(count -> count[0]).sum();
        int shut = chests.values().stream().mapToInt(count -> count[1]).sum();
        Map<String, Integer> alive = new TreeMap<>();
        world.residents.forEach(one -> alive.merge(one.kind(), 1, Integer::sum));
        System.out.printf("%s: %d chests of which %d are closed, %d places reached, %d lights, %s%n%s%n%s%n", mood, all, shut, reached.size(), light, alive, wrong,
                where.subList(0, Math.min(12, where.size())));
        assertNotNull(rail);
        assertTrue(all > 100 && light > 200, "Too little here");
        assertTrue(shut <= all / (mood.intact() ? 60 : 12));
        assertTrue(wrong.keySet().stream().allMatch(problem -> problem.startsWith("closed")), "Something is wrong: " + wrong);
    }

    private static int x(long key) {
        return (int) (key >> 38);
    }

    private static int z(long key) {
        return (int) (key << 26 >> 38);
    }

    private static HiddenLot lotAt(HiddenSite site, int x, int y, int z) {
        return site.lots().stream().filter(lot -> lot.contains(x, z) && y >= lot.bottom() && y < lot.top()).findFirst().orElse(null);
    }
}
