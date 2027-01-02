package io.github.trentmkelly.abandonedcities.map;

import io.github.trentmkelly.abandonedcities.game.Leaf;
import io.github.trentmkelly.abandonedcities.game.Reader;
import io.github.trentmkelly.abandonedcities.game.Text;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.RegionMap;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;

import java.util.Comparator;
import java.util.List;

/** Road maps, each of the land around the place where somebody first unfolded it. */
public final class RegionMaps {

    private RegionMaps() {
    }

    /** Once every tick for each map that somebody carries, and if {@code held} is set, has in a hand. */
    public static void carry(Leaf leaf, World world, Reader reader, boolean held) {
        boolean blank = leaf.number() < 0;
        if (reader.clock() % CityMaps.TICKS_PER_LOOK != 0 || !held && !blank) {
            return;
        }
        CityWorld cities = world.cities();
        boolean printed = !blank && world.hasMap(leaf.number());
        // Means nothing in other dimensions
        if (cities == null || printed && !world.isMapOfHere(leaf.number())) {
            return;
        }
        Planner planner = cities.planner();
        OpenSheet open = leaf.sheet();
        if (open == null) {
            Sheet sheet = RegionMap.sheet(planner, reader.x(), reader.z());
            open = new OpenSheet(sheet.centreX(), sheet.centreZ(), sheet);
            leaf.turnTo(open);
        }
        Sheet sheet = open.sheet();
        if (!printed) {
            int number = world.recall(PrintedMaps.KIND).print(world, open, null, () -> RegionMap.of(planner, sheet).draw());
            if (number >= 0) {
                leaf.show(number);
                describe(leaf, citiesOn(planner, sheet));
            } else if (held) {
                reader.tell(MapText.text("abandonedcities.map.reading"));
            }
        } else if (held) {
            reader.tell(Guide.of(reader).whereabouts(citiesOn(planner, sheet), reader.x(), reader.z()));
        }
    }

    private static List<City> citiesOn(Planner planner, Sheet sheet) {
        return RegionMap.of(planner, sheet).cities();
    }

    private static void describe(Leaf leaf, List<City> cities) {
        cities.stream().max(Comparator.comparingInt(City::radius)).ifPresent(largest -> leaf.notes(List.of(
                MapText.text("abandonedcities.region_map.around", largest.name()).in(Text.GRAY),
                MapText.text("abandonedcities.region_map.cities", cities.size()).in(Text.DARK_AQUA))));
    }
}
