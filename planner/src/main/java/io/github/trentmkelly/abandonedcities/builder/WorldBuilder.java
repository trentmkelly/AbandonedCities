package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.Highway;
import io.github.trentmkelly.abandonedcities.planner.Memo;
import io.github.trentmkelly.abandonedcities.planner.Planner;

import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

/** Builds whatever the planner decided, one chunk at a time. Safe to call from several threads. */
public final class WorldBuilder {

    private static final Map<String, Palette> PALETTES = Palette.all();
    private static final Map<String, List<String>> WORN = Palette.worn();
    private static final Map<String, List<Design>> DESIGNS = Design.all();

    /** Cities and highways hold a lot of data, so they are remembered by where they are. */
    private record Place(int cellX, int cellZ, boolean intact) {

        static Place of(City city, boolean intact) {
            return new Place(city.cellX(), city.cellZ(), intact);
        }
    }

    private record Link(Place from, Place to) {
    }

    private final long seed;
    private final Planner planner;
    private final int sea;
    private final Memo<Place, Site> sites = new Memo<>(12);
    private final Memo<Link, HighwayBuilder> highways = new Memo<>(64);

    public WorldBuilder(long seed, Planner planner, int seaLevel) {
        this.seed = seed;
        this.planner = planner;
        this.sea = seaLevel;
    }

    /**
     * Builds this chunk's part of any city or highway. The canvas is only asked for if there is something to build.
     *
     * @param intact  true for a city as it was before its end: the same streets and buildings without the damage
     */
    public void build(Supplier<Canvas> chunk, int minX, int minZ, boolean intact) {
        List<Site> cities = planner.citiesTouching(minX, minZ, minX + 15, minZ + 15).stream().map(city -> site(city, intact)).toList();
        List<Highway> roads = planner.highwaysNear(minX, minZ, minX + 15, minZ + 15);
        if (cities.isEmpty() && roads.isEmpty()) {
            return;
        }
        Canvas canvas = chunk.get();
        for (Site city : cities) {
            new StreetBuilder(city, canvas).build();
        }
        for (Highway road : roads) {
            highways.get(new Link(Place.of(road.from(), intact), Place.of(road.to(), intact)),
                    () -> new HighwayBuilder(seed, sea, planner, road, intact)).build(canvas, cities);
        }
        for (Site city : cities) {
            city.props.build(canvas);
            city.subway.build(canvas);
        }
    }

    private Site site(City city, boolean intact) {
        return sites.get(Place.of(city, intact), () -> new Site(seed, planner.layout(city),
                PALETTES.get(city.identity().material().id()), WORN, DESIGNS, intact));
    }
}
