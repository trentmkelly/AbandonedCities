package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.CityMap.Ink;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Place;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Style;
import org.junit.jupiter.api.Test;

import java.util.Arrays;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class CityMapTest {

    private static final Planner PLANNER = new Planner(3, new FakeTerrain(3), WorldOptions.DEFAULT, Catalog.builtIn());
    private static final List<CityMap> MAPS = PLANNER.citiesIn(-6000, -6000, 6000, 6000).stream().limit(4)
            .map(city -> CityMap.of(PLANNER, city)).toList();

    @Test
    void everyLandmarkIsMarkedOnTheMapOfTheCity() {
        for (CityMap map : MAPS) {
            Sheet sheet = map.sheet(Style.CITY, 0, 0, null);
            assertTrue(map.landmarks().size() > 1, map.city().name());
            assertEquals(map.landmarks(), map.placesOn(sheet));
            assertEquals(map.landmarks().size(), map.iconsOn(sheet).size());
            Sheet subway = map.sheet(Style.SUBWAY, 0, 0, null);
            map.stations().forEach(station -> assertTrue(subway.shows(station.x(), station.z()), station.name()));
            map.iconsOn(sheet).forEach(icon -> assertTrue(sheet.shows(icon.x(), icon.z()), map.city().name() + " " + icon));
        }
    }

    @Test
    void picturesShowTheCity() {
        for (CityMap map : MAPS) {
            for (Style style : List.of(Style.CITY, Style.DISTRICT, Style.SUBWAY)) {
                Ink[] pixels = map.draw(map.sheet(style, map.city().x(), map.city().z(), null));
                assertEquals(CityMap.SIZE * CityMap.SIZE, pixels.length);
                long land = Arrays.stream(pixels).filter(ink -> ink != Ink.PAPER && ink != Ink.WATER).count();
                assertTrue(land > pixels.length / 6, map.city().name() + " " + style + " shows only " + land);
            }
        }
    }

    /** Walks across a city and back, and looks at the close-up on every step. */
    @Test
    void closeUpsFollowTheReaderWithoutFlickering() {
        CityMap map = MAPS.getFirst();
        City city = map.city();
        Sheet sheet = null;
        int turns = 0;
        for (int step = 0; step < 4 * city.radius(); step++) {
            double x = city.x() - city.radius() + (step < 2 * city.radius() ? step : 4 * city.radius() - step);
            Sheet next = map.sheet(Style.DISTRICT, x, city.z() + step % 3, sheet);
            assertTrue(next.shows(x, city.z()), "Reader is off the map at " + x);
            turns += next.equals(sheet) ? 0 : 1;
            sheet = next;
        }
        assertTrue(turns < 4 * city.radius() / 64, turns + " turns");
    }

    @Test
    void directionsMatchTheMap() {
        Place place = new Place("library", "Library", 100, 100, 90, 90, 110, 110);
        assertEquals(0, place.directionFrom(100, 200));
        assertEquals(2, place.directionFrom(0, 100));
        assertEquals(3, place.directionFrom(0, 0));
        assertEquals(6, place.directionFrom(200, 100));
        assertEquals(0, place.distanceTo(95, 105));
        assertEquals(90, place.distanceTo(0, 100));
    }
}
