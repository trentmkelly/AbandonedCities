package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.CityMap.Ink;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import org.junit.jupiter.api.Test;

import java.util.Arrays;
import java.util.stream.LongStream;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class RegionMapTest {

    @Test
    void showsSeveralCitiesAndTheRoadsBetweenThem() {
        long cities = LongStream.range(0, 6).map(seed -> {
            Planner planner = new Planner(seed, new FakeTerrain(seed), WorldOptions.DEFAULT, Catalog.builtIn());
            Sheet sheet = RegionMap.sheet(planner, 900, -700);
            assertTrue(sheet.shows(900, -700));
            assertEquals(sheet, RegionMap.sheet(planner, 1000, -800), "Neighbours should share a map");
            RegionMap map = RegionMap.of(planner, sheet);
            Ink[] picture = map.draw();
            assertArrayEquals(picture, RegionMap.of(planner, sheet).draw());
            assertEquals(CityMap.SIZE * CityMap.SIZE, picture.length);
            assertTrue(Arrays.stream(picture).filter(ink -> ink == Ink.HIGHWAY).count() > 60);
            for (City city : map.cities()) {
                assertTrue(sheet.shows(city.x(), city.z()));
            }
            return map.cities().size();
        }).sum();
        assertTrue(cities > 6 * 5, "Only " + cities + " cities on six maps");
    }

    @Test
    void isNeverWiderThanAMapCanBe() {
        for (int spacing : new int[]{512, 2000, 10000, 60000, 1000000}) {
            Planner planner = new Planner(1, new FakeTerrain(1), WorldOptions.withSpacing(spacing), Catalog.builtIn());
            int scale = RegionMap.sheet(planner, 0, 0).scale();
            assertTrue(scale >= 4 && scale <= CityMap.WIDEST);
        }
    }
}
