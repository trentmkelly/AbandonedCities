package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.builder.WorldBuilderTest.Place;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.Road;
import io.github.trentmkelly.abandonedcities.planner.Town;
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

class TownTest {

    private static List<Town> towns(Place place) {
        return place.planner().townsIn(-4000, -4000, 4000, 4000);
    }

    @Test
    void townsDoNotDependOnOrder() {
        Town town = towns(Place.of(1)).stream().filter(one -> one.access().highway() != null).findFirst().orElseThrow();
        assertEquals(Place.of(1).build(town.gateX(), town.gateZ(), 9).hash(), Place.of(1).build(town.gateX(), town.gateZ(), 9).hash());
    }

    @Test
    void buildingsInTownsCanBeExplored() {
        explore(false);
    }

    @Test
    void intactBuildingsInTownsCanBeExplored() {
        explore(true);
    }

    /** Walks in from every street, up the stairs of each house and through the door of each landmark. */
    private static void explore(boolean intact) {
        int buildings = 0;
        int entered = 0;
        int climbed = 0;
        int landmarks = 0;
        List<String> closed = new ArrayList<>();
        Set<String> designs = new HashSet<>();
        for (long seed = 1; seed <= 3; seed++) {
            Place place = Place.of(seed);
            for (Town town : towns(place)) {
                TestWorld world = place.build(town.x(), town.z(), town.reach() / 16 + 1, intact);
                Site site = place.site(town, intact);
                Map<Integer, Integer> starts = new HashMap<>();
                for (int x = world.minX; x < world.minX + world.size; x += 3) {
                    for (int z = world.minZ; z < world.minZ + world.size; z += 3) {
                        if (site.layout.lots().roadAt(x, z) != null) {
                            starts.putAll(world.standingPlaces(x, z, 0, site.ground.halves(x, z)));
                        }
                    }
                }
                Set<Long> reached = world.walk(starts);
                for (Lot lot : site.layout.lots().lots()) {
                    if (lot.landmark() >= 0) {
                        if (site.structure(lot) instanceof Designed building) {
                            landmarks++;
                            designs.add(building.design.id);
                            if (!isOpen(building, reached)) {
                                closed.add(building.design.id + " in " + town.name() + " (seed " + seed + ") at " + building.door()[0] + " " + building.floor() + " " + building.door()[1]);
                            }
                        }
                        continue;
                    }
                    Building building = site.building(lot);
                    if (building != null && !building.isRuined()) {
                        buildings++;
                        entered += WorldBuilderTest.isReached(building, reached, 0) ? 1 : 0;
                        climbed += WorldBuilderTest.isReached(building, reached, building.storeys() - 1) ? 1 : 0;
                    }
                }
            }
        }
        System.out.printf("Of %d buildings, %d can be entered and %d climbed. Of %d landmarks (%d designs), %d are closed: %s%n",
                buildings, entered, climbed, landmarks, designs.size(), closed.size(), closed);
        assertTrue(buildings > 300, "Only " + buildings + " buildings to test with");
        assertTrue(entered > buildings * 0.95, entered + " of " + buildings + " can be entered");
        assertTrue(climbed > buildings * 0.93, climbed + " of " + buildings + " can be climbed");
        assertTrue(landmarks > 40 && closed.size() <= landmarks * 0.05, closed + " cannot be entered");
    }

    private static boolean isOpen(Designed building, Set<Long> reached) {
        int[] door = building.door();
        for (int feet = building.floor() * 2 - 1; feet <= building.floor() * 2 + 2; feet++) {
            for (int side = -2; side <= 2; side++) {
                if (reached.contains(TestWorld.key(door[0] + side, feet, door[1])) || reached.contains(TestWorld.key(door[0], feet, door[1] + side))) {
                    return true;
                }
            }
        }
        return false;
    }

    /** From the main street onto the country road, and from there onto the highway. */
    @Test
    void countryRoadsLeadFromTheTownToTheHighway() {
        int roads = 0;
        List<String> broken = new ArrayList<>();
        for (long seed = 1; seed <= 4; seed++) {
            Place place = Place.of(seed);
            for (Town town : towns(place)) {
                Road road = place.planner().roadTo(town);
                if (road == null) {
                    continue;
                }
                roads++;
                RoadBuilder highway = RoadBuilder.highway(7, place.terrain().seaLevel(), place.planner(), town.access().highway(), Mood.WHOLE, null);
                double[] heights = RoadBuilder.country(7, place.terrain().seaLevel(), place.planner(), town, road, highway, Mood.WHOLE).heights();
                List<Road.Point> points = road.points();
                Road.Point join = points.getLast();
                String name = town.name() + " (seed " + seed + ")";
                TestWorld end = place.build(join.x(), join.z(), 3, true);
                int i = points.size() - 1;
                while (i > 0 && Math.hypot(points.get(i).x() - join.x(), points.get(i).z() - join.z()) < 26) {
                    i--;
                }
                Road.Point before = points.get(i);
                if (!leads(end, before.x(), before.z(), heights[i], join.x(), join.z(), heights[points.size() - 1])) {
                    broken.add(name + " does not join the highway at " + join);
                }
                TestWorld start = place.build(town.gateX(), town.gateZ(), 3, true);
                i = 0;
                while (i < points.size() - 1 && Math.hypot(points.get(i).x() - town.gateX(), points.get(i).z() - town.gateZ()) < 26) {
                    i++;
                }
                Site site = place.site(town, true);
                int inX = town.gateX() - town.access().dirX() * 20;
                int inZ = town.gateZ() - town.access().dirZ() * 20;
                if (!leads(start, inX, inZ, site.ground.halves(inX, inZ) / 2.0, points.get(i).x(), points.get(i).z(), heights[i])) {
                    broken.add(name + " has no way out at " + town.gateX() + ", " + town.gateZ());
                }
            }
        }
        System.out.println(roads + " country roads, broken: " + broken);
        assertTrue(roads > 20, "Only " + roads + " roads to test with");
        assertTrue(broken.size() <= roads * 0.05, broken.toString());
    }

    private static boolean leads(TestWorld world, int x, int z, double y, int toX, int toZ, double toY) {
        Set<Long> reached = world.walk(world.standingPlaces(x, z, 1, (int) Math.round(y * 2)));
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                for (int feet = (int) (toY * 2) - 3; feet <= toY * 2 + 3; feet++) {
                    if (reached.contains(TestWorld.key(toX + dx, feet, toZ + dz))) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    @Test
    void longLinesOfSignsAreBroken() {
        assertEquals(List.of("Lost? So", "are we.", "Port", "Thornrow", "Tourist", "Office"), Roadside.wrap("Lost? So are we.\nPort Thornrow Tourist Office", 8));
        assertEquals(List.of("New Calris  790"), Roadside.wrap("New Calris  790", 40));
    }

    @Test
    void intactTownsShowNoDamage() {
        Pattern damage = Pattern.compile("cobweb|moss_carpet|leaf_litter|cracked|mossy|concrete_powder|coal_block|^vine|^snow\\[|dead_bush");
        // Whatever a design was drawn with belongs to it
        Set<String> drawn = new HashSet<>();
        Design.all(Realm.OVERWORLD).values()
                .forEach(designs -> designs.forEach(design -> design.names(0).forEach(block -> drawn.add(Skin.nameOf(block)))));
        for (long seed = 1; seed <= 2; seed++) {
            Place place = Place.of(seed);
            for (Town town : towns(place)) {
                for (String block : place.build(town.x(), town.z(), 6, true).names()) {
                    assertTrue(!damage.matcher(block).find() || drawn.contains(Skin.nameOf(block)), town.name() + ": " + block);
                }
            }
        }
    }
}
