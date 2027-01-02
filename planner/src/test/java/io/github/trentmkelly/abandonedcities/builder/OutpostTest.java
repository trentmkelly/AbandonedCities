package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.builder.WorldBuilderTest.Place;
import io.github.trentmkelly.abandonedcities.planner.Highway;
import io.github.trentmkelly.abandonedcities.planner.Outpost;
import io.github.trentmkelly.abandonedcities.planner.Road;
import io.github.trentmkelly.abandonedcities.planner.Town;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class OutpostTest {

    private static List<Outpost> outposts(Place place, Outpost.Kind kind) {
        return place.planner().highwaysNear(-3000, -3000, 3000, 3000).stream().flatMap(highway -> place.planner().outpostsOn(highway).stream())
                .filter(outpost -> outpost.kind() == kind).toList();
    }

    /** x, z and the middle of the highway this far along it. */
    private static int[] at(Highway highway, double along) {
        double passed = 0;
        List<Road.Point> points = highway.road().points();
        for (int i = 1; i < points.size(); i++) {
            Road.Point a = points.get(i - 1);
            Road.Point b = points.get(i);
            double length = Math.hypot(b.x() - a.x(), b.z() - a.z());
            if (passed + length >= along) {
                double t = (along - passed) / length;
                return new int[]{(int) (a.x() + (b.x() - a.x()) * t), (int) (a.z() + (b.z() - a.z()) * t)};
            }
            passed += length;
        }
        return new int[]{points.getLast().x(), points.getLast().z()};
    }

    private static Set<Long> walkFrom(TestWorld world, RoadBuilder road, Highway highway, double along) {
        int[] start = at(highway, along);
        return world.walk(world.standingPlaces(start[0], start[1], 3, (int) Math.round(road.heightAt(along) * 2)));
    }

    private static boolean isReached(Set<Long> reached, int x, int z, double y, int around) {
        for (int dx = -around; dx <= around; dx++) {
            for (int dz = -around; dz <= around; dz++) {
                for (int feet = (int) (y * 2) - 3; feet <= y * 2 + 3; feet++) {
                    if (reached.contains(TestWorld.key(x + dx, feet, z + dz))) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** From one end to the other, into every hut, and to everybody who lives there. */
    @Test
    void bridgesCanBeCrossedAndEveryHutVisited() {
        int villages = 0;
        int huts = 0;
        List<String> wrong = new ArrayList<>();
        Set<String> designs = new HashSet<>();
        List<Integer> people = new ArrayList<>();
        for (long seed = 1; seed <= 3; seed++) {
            Place place = Place.of(seed);
            WorldBuilder builder = new WorldBuilder(7, place.planner(), place.terrain().seaLevel());
            for (Outpost outpost : outposts(place, Outpost.Kind.BRIDGE).stream().limit(8).toList()) {
                villages++;
                RoadBuilder road = builder.highway(outpost.highway(), Mood.RUINED);
                TestWorld world = place.build(outpost.x(), outpost.z(), 6);
                Set<Long> reached = walkFrom(world, road, outpost.highway(), outpost.from() - 8);
                String name = "seed " + seed + " at " + outpost.x() + " " + outpost.z();
                int[] end = at(outpost.highway(), outpost.to() + 8);
                if (!isReached(reached, end[0], end[1], road.heightAt(outpost.to() + 8), 2)) {
                    wrong.add(name + " cannot be crossed");
                }
                BridgeVillage village = (BridgeVillage) road.camps().stream().filter(camp -> camp.covers((outpost.from() + outpost.to()) / 2)).findFirst().orElseThrow();
                if (village.huts().size() < 2) {
                    wrong.add(name + " has only " + village.huts().size() + " huts");
                }
                for (Designed hut : village.huts()) {
                    huts++;
                    designs.add(hut.design.id);
                    if (!isReached(reached, hut.door()[0], hut.door()[1], hut.floor(), 0)) {
                        wrong.add(name + ": " + hut.design.id + " is closed");
                    }
                }
                boolean held = outpost.holder() == Outpost.Holder.PILLAGERS;
                List<TestWorld.Resident> villagers = world.residents.stream().filter(one -> one.kind().equals("villager")).toList();
                assertEquals(held, villagers.isEmpty(), name);
                assertEquals(held, world.residents.stream().anyMatch(one -> one.kind().equals("pillager") || one.kind().equals("vindicator")), name);
                people.add((int) world.residents.stream().filter(one -> !one.kind().equals("villager") == held).count());
                for (TestWorld.Resident villager : villagers) {
                    if (!isReached(reached, villager.x(), villager.z(), villager.y(), 1)) {
                        wrong.add(name + ": nobody can get to " + villager);
                    }
                }
            }
        }
        System.out.printf("%d bridges with %d huts (%d designs), people %s; wrong: %s%n", villages, huts, designs.size(), people, wrong);
        assertTrue(villages >= 15 && designs.size() >= 14, villages + " bridges, " + designs);
        assertTrue(people.stream().allMatch(count -> count <= 14), people.toString());
        assertTrue(wrong.size() <= villages * 0.1, wrong.toString());
    }

    @Test
    void roadblocksLeaveAWayThrough() {
        int found = 0;
        List<String> closed = new ArrayList<>();
        Set<Outpost.Holder> holders = new HashSet<>();
        for (long seed = 1; seed <= 3; seed++) {
            Place place = Place.of(seed);
            WorldBuilder builder = new WorldBuilder(7, place.planner(), place.terrain().seaLevel());
            for (Outpost outpost : outposts(place, Outpost.Kind.ROADBLOCK)) {
                found++;
                holders.add(outpost.holder());
                RoadBuilder road = builder.highway(outpost.highway(), Mood.RUINED);
                assertEquals(1, road.camps().stream().filter(camp -> camp.covers((outpost.from() + outpost.to()) / 2)).count());
                TestWorld world = place.build(outpost.x(), outpost.z(), 2);
                int[] end = at(outpost.highway(), outpost.to() + 8);
                if (!isReached(walkFrom(world, road, outpost.highway(), outpost.from() - 8), end[0], end[1], road.heightAt(outpost.to() + 8), 2)) {
                    closed.add("seed " + seed + " at " + outpost.x() + " " + outpost.z());
                }
            }
        }
        System.out.println(found + " roadblocks held by " + holders + ", closed: " + closed);
        assertTrue(found > 30, "Only " + found);
        assertEquals(Set.of(Outpost.Holder.values()), holders);
        assertEquals(List.of(), closed);
    }

    /** Somebody lives in them, and visitors can get in from the highway and to everybody's door. */
    @Test
    void someTownsAreStillLivedIn() {
        int towns = 0;
        List<Integer> people = new ArrayList<>();
        List<String> wrong = new ArrayList<>();
        for (long seed = 1; seed <= 5; seed++) {
            Place place = Place.of(seed);
            for (Town town : place.planner().townsIn(-8000, -8000, 8000, 8000).stream().filter(Town::isInhabited).limit(3).toList()) {
                towns++;
                TestWorld world = place.build(town.x(), town.z(), town.reach() / 16 + 1);
                Road road = place.planner().roadTo(town);
                Road.Point outside = road.points().stream().filter(point -> Math.hypot(point.x() - town.gateX(), point.z() - town.gateZ()) > 16)
                        .findFirst().orElse(road.points().getLast());
                Set<Long> reached = world.walk(world.standingPlaces(outside.x(), outside.z(), 2, (int) Math.round(outside.y() * 2)));
                String name = town.name() + " (seed " + seed + ") at " + town.x() + " " + town.z();
                List<TestWorld.Resident> villagers = world.residents.stream().filter(one -> one.kind().equals("villager")).toList();
                people.add(villagers.size());
                for (TestWorld.Resident villager : villagers) {
                    if (!isReached(reached, villager.x(), villager.z(), villager.y(), 1)) {
                        wrong.add(name + ": " + villager);
                    }
                }
                Set<String> beds = world.names().stream().filter(block -> block.contains("_bed[")).collect(Collectors.toSet());
                assertTrue(!beds.isEmpty(), name);
                assertEquals(List.of(), place.build(town.x(), town.z(), 4, true).residents, "Nobody lives in worlds without an end");
            }
        }
        System.out.println(towns + " inhabited towns with " + people + " villagers, out of reach: " + wrong);
        assertTrue(towns >= 8, "Only " + towns);
        assertTrue(people.stream().allMatch(count -> count >= 3 && count <= 12), people.toString());
        assertTrue(wrong.size() <= towns * 0.3, wrong.toString());
    }

    @Test
    void outpostsDoNotDependOnOrder() {
        Outpost outpost = outposts(Place.of(1), Outpost.Kind.BRIDGE).getFirst();
        assertEquals(Place.of(1).build(outpost.x(), outpost.z(), 6).hash(), Place.of(1).build(outpost.x(), outpost.z(), 6).hash());
    }
}
