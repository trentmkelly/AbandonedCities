package io.github.trentmkelly.abandonedcities.planner;

import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

import java.util.ArrayDeque;
import java.util.Arrays;
import java.util.Deque;
import java.util.List;
import java.util.stream.IntStream;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class CityLayoutTest {

    private static List<CityLayout> layouts;

    @BeforeAll
    static void layOutCities() {
        layouts = IntStream.range(200, 206).parallel().mapToObj(seed -> {
            Planner planner = planner(seed);
            return planner.citiesIn(-7000, -7000, 7000, 7000).stream().map(planner::layout).toList();
        }).flatMap(List::stream).toList();
        assertTrue(layouts.size() > 25, "Only " + layouts.size() + " cities to test with");
    }

    private static Planner planner(long seed) {
        return new Planner(seed, new FakeTerrain(seed), WorldOptions.DEFAULT, Catalog.builtIn());
    }

    @Test
    void sameCityTwiceIsIdentical() {
        City city = layouts.getFirst().plan().city();
        CityLayout again = planner(200).layout(city);
        assertEquals(layouts.getFirst().streets(), again.streets());
        assertEquals(layouts.getFirst().lots().lots(), again.lots().lots());
        assertEquals(layouts.getFirst().subway(), again.subway());
    }

    /** Walks the painted roads from the middle of town and expects to reach nearly all of them. */
    @Test
    void youCanWalkEveryStreet() {
        for (CityLayout layout : layouts) {
            CityPlan plan = layout.plan();
            int size = plan.width() / 2;
            boolean[] seen = new boolean[size * size];
            Deque<Integer> open = new ArrayDeque<>();
            for (int i = 0; i < seen.length; i++) {
                double fromCentre = Math.hypot(plan.minX() + i % size * 2 - plan.city().x(), plan.minZ() + i / size * 2 - plan.city().z());
                if (fromCentre < 25 && paved(layout, i, size)) {
                    seen[i] = true;
                    open.add(i);
                }
            }
            while (!open.isEmpty()) {
                int i = open.poll();
                for (int next : new int[]{i - 1, i + 1, i - size, i + size}) {
                    if (next >= 0 && next < seen.length && !seen[next] && paved(layout, next, size)) {
                        seen[next] = true;
                        open.add(next);
                    }
                }
            }
            long total = IntStream.range(0, seen.length).filter(i -> paved(layout, i, size)).count();
            long reached = IntStream.range(0, seen.length).filter(i -> seen[i]).count();
            assertTrue(reached > total * 0.985, plan.city().name() + ": reached " + reached + " of " + total);
        }
    }

    private static boolean paved(CityLayout layout, int i, int size) {
        int x = layout.plan().minX() + i % size * 2;
        int z = layout.plan().minZ() + i / size * 2;
        return layout.lots().roadAt(x, z) != null || layout.lots().isPavement(x, z);
    }

    @Test
    void buildingsStandOnTheirOwnDryLot() {
        for (CityLayout layout : layouts) {
            CityPlan plan = layout.plan();
            for (int x = plan.minX(); x < plan.minX() + plan.width(); x += 6) {
                for (int z = plan.minZ(); z < plan.minZ() + plan.width(); z += 6) {
                    if (layout.lots().isBuilt(x, z)) {
                        Lot lot = layout.lots().lotAt(x, z);
                        assertNotNull(lot);
                        assertTrue(lot.storeys() > 0 && x >= lot.minX() && x <= lot.maxX() && z >= lot.minZ() && z <= lot.maxZ());
                        assertTrue(plan.heightAt(x, z) > plan.seaLevel() - 1.5, plan.city().name());
                    }
                }
            }
        }
    }

    /** Landmarks leave strips of land around them, which once were built up as they were: walls with windows, one room deep and fifteen storeys high. */
    @Test
    void tallBuildingsAreNotThin() {
        for (CityLayout layout : layouts) {
            for (Lot lot : layout.lots().lots()) {
                if (lot.storeys() == 0 || lot.use() == Lot.Use.LANDMARK || lot.use() == Lot.Use.HOUSE) {
                    continue;
                }
                int least = lot.storeys() > 5 ? 10 : lot.storeys() > 2 ? 8 : 6;
                for (int x = lot.minX(); x <= lot.maxX(); x += 2) {
                    for (int z = lot.minZ(); z <= lot.maxZ(); z += 2) {
                        if (covers(layout, lot, x, z)) {
                            assertTrue(isInSquare(layout, lot, x, z, least), layout.plan().city().name() + ": less than " + least + " blocks wide at " + x + ", " + z + ", but has " + lot.storeys() + " storeys");
                        }
                    }
                }
            }
        }
    }

    private static boolean covers(CityLayout layout, Lot lot, int x, int z) {
        // Slanted edges cut corners off some of these pieces of two by two blocks
        return IntStream.range(0, 4).anyMatch(i -> layout.lots().lotAt(x + i % 2, z + i / 2) == lot && layout.lots().isBuilt(x + i % 2, z + i / 2));
    }

    /** True if some square of this size, full of the same building, covers this place. */
    private static boolean isInSquare(CityLayout layout, Lot lot, int x, int z, int side) {
        for (int fromX = x - side + 2; fromX <= x; fromX += 2) {
            for (int fromZ = z - side + 2; fromZ <= z; fromZ += 2) {
                int left = fromX;
                int top = fromZ;
                if (IntStream.range(0, side * side / 4).allMatch(i -> covers(layout, lot, left + i % (side / 2) * 2, top + i / (side / 2) * 2))) {
                    return true;
                }
            }
        }
        return false;
    }

    @Test
    void downtownStandsOutAndCitiesAreFull() {
        for (CityLayout layout : layouts) {
            String name = layout.plan().city().name();
            double towers = average(layout, CityPlan.District.DOWNTOWN);
            double suburbs = average(layout, CityPlan.District.SUBURB);
            assertTrue(Double.isNaN(towers) || Double.isNaN(suburbs) || towers > suburbs * 2, name + ": " + towers + " against " + suburbs);
            double used = layout.lots().lots().stream().filter(lot -> lot.use() != Lot.Use.YARD).mapToInt(Lot::area).sum();
            double all = layout.lots().lots().stream().mapToInt(Lot::area).sum();
            assertTrue(used / all > 0.5, name + " uses only " + used / all + " of its land");
        }
    }

    private static double average(CityLayout layout, CityPlan.District district) {
        return layout.lots().lots().stream().filter(lot -> lot.district() == district && lot.storeys() > 0
                && lot.use() != Lot.Use.LANDMARK).mapToInt(Lot::storeys).average().orElse(Double.NaN);
    }

    @Test
    void subwayLinesMeetInTheMiddle() {
        long withSubway = layouts.stream().filter(layout -> !layout.subway().lines().isEmpty()).count();
        assertTrue(withSubway > 0 && withSubway < layouts.size(), withSubway + " of " + layouts.size() + " have a subway");
        for (CityLayout layout : layouts) {
            for (Subway.Line line : layout.subway().lines()) {
                assertTrue(line.stops().contains(0) && line.stops().size() > 2);
                assertEquals(line.stops().size(), Arrays.stream(line.stops().toArray()).distinct().count());
            }
        }
    }
}
