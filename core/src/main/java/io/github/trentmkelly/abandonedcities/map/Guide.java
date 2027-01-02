package io.github.trentmkelly.abandonedcities.map;

import io.github.trentmkelly.abandonedcities.game.Reader;
import io.github.trentmkelly.abandonedcities.game.Text;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Place;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Style;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Tells readers what is close by. */
record Guide(boolean inInk) {

    private static final String[] ARROWS = {"↑", "↗", "→", "↘", "↓", "↙", "←", "↖"};
    private static final int NEARBY = 3;
    /** How far down somebody looks, in degrees, before the map is held up in full. */
    private static final int RAISED = 25;
    private static final int INK = 0x2B1A12;
    private static final int RED_INK = 0x9A1E10;

    /** Looking down lifts the map to where this text appears, so it is written in ink instead of light. */
    static Guide of(Reader reader) {
        return new Guide(reader.pitch() > RAISED && reader.isOffHandFree());
    }

    Text whereabouts(CityMap map, Sheet sheet, double x, double z) {
        City city = map.city();
        double far = Math.hypot(city.x() - x, city.z() - z);
        if (far > city.radius() * 1.5) {
            return away(city.name(), far, towards(city, x, z));
        }
        boolean subway = sheet.style() == Style.SUBWAY;
        List<Text> parts = new ArrayList<>();
        // One of each kind says more than three police stations
        Set<String> seen = new HashSet<>();
        for (Place place : CityMap.nearest(subway ? map.stations() : map.landmarks(), x, z, Integer.MAX_VALUE)) {
            if (seen.size() < NEARBY && seen.add(subway ? place.name() : place.id())) {
                add(parts, place.name(), place.distanceTo(x, z), place.directionFrom(x, z));
            }
        }
        return Text.join(parts);
    }

    /** The closest cities, and how far it is to their outskirts. */
    Text whereabouts(List<City> cities, double x, double z) {
        List<Text> parts = new ArrayList<>();
        cities.stream().sorted(Comparator.comparingDouble(city -> PrintedMaps.beyond(city, x, z))).limit(NEARBY)
                .forEach(city -> add(parts, city.name(), PrintedMaps.beyond(city, x, z), towards(city, x, z)));
        return Text.join(parts);
    }

    private void add(List<Text> parts, String name, double distance, int direction) {
        if (!parts.isEmpty()) {
            parts.add(paint(Text.plain("  ·  "), Text.DARK_GRAY, INK));
        }
        parts.add(distance < 1 ? paint(MapText.text("abandonedcities.map.here", name), Text.GOLD, RED_INK) : away(name, distance, direction));
    }

    private static int towards(City city, double x, double z) {
        return new Place("", "", city.x(), city.z(), 0, 0, 0, 0).directionFrom(x, z);
    }

    private Text away(String name, double distance, int direction) {
        return paint(MapText.text("abandonedcities.map.away", name, paint(Text.plain(ARROWS[direction]), Text.GOLD, RED_INK),
                paint(Text.plain(Integer.toString((int) distance)), Text.GRAY, INK)), Text.WHITE, INK);
    }

    private Text paint(Text text, int light, int ink) {
        return inInk ? text.inInk(ink) : text.in(light);
    }
}
