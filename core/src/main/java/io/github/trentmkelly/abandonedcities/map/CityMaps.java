package io.github.trentmkelly.abandonedcities.map;

import io.github.trentmkelly.abandonedcities.game.Leaf;
import io.github.trentmkelly.abandonedcities.game.Reader;
import io.github.trentmkelly.abandonedcities.game.Text;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Style;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Street maps, each of the city it was found in. They are some of the game's own maps underneath, so holding them, item frames
 * and the markers of players all work as usual; only the picture and the icons are ours.
 */
public final class CityMaps {

    public static final int TICKS_PER_LOOK = 10;

    private CityMaps() {
    }

    /** Once every tick for each map that somebody carries, and if {@code held} is set, has in a hand. */
    public static void carry(Leaf leaf, World world, Reader reader, boolean held) {
        boolean blank = leaf.number() < 0;
        boolean look = reader.clock() % TICKS_PER_LOOK == 0;
        if (!look && !blank || !held && !blank) {
            return;
        }
        CityWorld cities = world.cities();
        City city = cities == null ? null : cityOf(leaf, cities, reader, look);
        CityMap map = city == null ? null : world.recall(PrintedMaps.KIND).survey(cities.planner(), city);
        if (map == null) {
            return;
        }
        OpenSheet open = leaf.sheet();
        if (open == null) {
            open = new OpenSheet(city.x(), city.z(), map.sheet(Style.CITY, reader.x(), reader.z(), null));
            name(leaf, map);
        } else if (held) {
            open = open.turnedTo(map.sheet(open.sheet().style(), reader.x(), reader.z(), open.sheet()));
        }
        show(leaf, world, open, map);
        if (held && look) {
            reader.tell(Guide.of(reader).whereabouts(map, open.sheet(), reader.x(), reader.z()));
        }
    }

    /** Turns the map over to its next sheet. False if there is no city for it. */
    public static boolean turn(Leaf leaf, World world, Reader reader) {
        CityWorld cities = world.cities();
        City city = cities == null ? null : cityOf(leaf, cities, reader, true);
        if (city == null) {
            reader.tell(MapText.text("abandonedcities.map.nowhere"));
            return false;
        }
        CityMap map = world.recall(PrintedMaps.KIND).survey(cities.planner(), city);
        OpenSheet open = leaf.sheet();
        if (map == null || open == null) {
            reader.tell(MapText.text("abandonedcities.map.reading"));
            return true;
        }
        Style next = switch (open.sheet().style()) {
            case CITY -> Style.DISTRICT;
            case DISTRICT -> map.hasSubway() ? Style.SUBWAY : Style.CITY;
            case SUBWAY, REGION -> Style.CITY;
        };
        show(leaf, world, open.turnedTo(map.sheet(next, reader.x(), reader.z(), null)), map);
        return true;
    }

    /** The city on the map, or the one around whoever unfolds it for the first time. */
    private static City cityOf(Leaf leaf, CityWorld cities, Reader reader, boolean search) {
        OpenSheet open = leaf.sheet();
        if (open == null) {
            return search ? PrintedMaps.nearest(cities.planner(), reader.x(), reader.z()) : null;
        }
        List<City> there = cities.planner().citiesIn(open.cityX(), open.cityZ(), open.cityX(), open.cityZ());
        return there.isEmpty() ? null : there.get(0);
    }

    private static void show(Leaf leaf, World world, OpenSheet open, CityMap map) {
        if (!open.equals(leaf.sheet())) {
            leaf.turnTo(open);
        }
        // Until the new sheet is ready, the old one stays in view
        int number = world.recall(PrintedMaps.KIND).print(world, open, map, () -> map.draw(open.sheet()));
        if (number >= 0 && number != leaf.number()) {
            leaf.show(number);
            leaf.mark(map, open.sheet());
        }
    }

    private static void name(Leaf leaf, CityMap map) {
        City city = map.city();
        leaf.title(MapText.text("item.abandonedcities.city_map.of", city.name()));
        List<Text> lines = new ArrayList<>();
        lines.add(Text.plain(city.identity().purpose().name()).in(Text.GRAY));
        lines.add(MapText.text("abandonedcities.map.landmarks").in(Text.GRAY));
        Map<String, Integer> counts = new LinkedHashMap<>();
        map.landmarks().stream().filter(place -> !place.id().equals("square")).forEach(place -> counts.merge(place.name(), 1, Integer::sum));
        counts.forEach((name, count) -> lines.add(Text.plain(" ").then(count == 1 ? Text.plain(name)
                : MapText.text("abandonedcities.map.several", name, count)).in(Text.DARK_AQUA)));
        lines.add(MapText.text("abandonedcities.map.hint").in(Text.DARK_GRAY));
        leaf.notes(lines);
    }
}
