package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.Highway;
import io.github.trentmkelly.abandonedcities.planner.Memo;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.Road;
import io.github.trentmkelly.abandonedcities.planner.Town;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

/** Builds whatever the planner decided, one chunk at a time. Safe to call from several threads. */
public final class WorldBuilder {

    /** What the cities of one realm are made of. */
    private record Stock(Map<String, Palette> palettes, Map<String, List<String>> worn, Map<String, List<Design>> designs) {

        Stock(Realm realm) {
            this(Palette.all(realm), Palette.worn(realm), Design.all(realm));
        }
    }

    private static final Memo<Realm, Stock> STOCKS = new Memo<>(Realm.values().length + 1);

    /** Cities and highways hold a lot of data, so they are remembered by where they are. */
    private record Place(int cellX, int cellZ, boolean town, boolean intact) {

        static Place of(City city, boolean intact) {
            return new Place(city.cellX(), city.cellZ(), city.isTown(), intact);
        }
    }

    private record Link(Place from, Place to) {
    }

    private final long seed;
    private final Planner planner;
    private final int sea;
    private final Stock stock;
    private final Memo<Place, Site> sites = new Memo<>(12);
    private final Memo<Place, Site> towns = new Memo<>(12);
    private final Memo<Link, RoadBuilder> highways = new Memo<>(64);
    private final Memo<Place, RoadBuilder> countryRoads = new Memo<>(64);

    public WorldBuilder(long seed, Planner planner, int seaLevel) {
        this.seed = seed;
        this.planner = planner;
        this.sea = seaLevel;
        this.stock = STOCKS.get(planner.realm(), () -> new Stock(planner.realm()));
    }

    /**
     * Builds this chunk's part of any city, town or road. The canvas is only asked for if there is something to build.
     *
     * @param intact  true for a city as it was before its end: the same streets and buildings without the damage
     */
    public void build(Supplier<Canvas> chunk, int minX, int minZ, boolean intact) {
        List<Site> cities = new ArrayList<>();
        planner.citiesTouching(minX, minZ, minX + 15, minZ + 15).forEach(city -> cities.add(site(city, intact)));
        List<Highway> roads = planner.highwaysNear(minX, minZ, minX + 15, minZ + 15);
        List<Town> towns = planner.townsTouching(minX, minZ, minX + 15, minZ + 15);
        for (Town town : towns) {
            if (Math.max(Math.abs(town.x() - minX - 8), Math.abs(town.z() - minZ - 8)) < town.reach() + 16) {
                cities.add(site(town, intact));
            }
        }
        if (cities.isEmpty() && roads.isEmpty() && towns.isEmpty()) {
            return;
        }
        Canvas canvas = chunk.get();
        Underworld under = planner.realm() == Realm.NETHER ? new Underworld(canvas, planner) : null;
        if (under != null) {
            canvas = under;
            cities.forEach(under::hollow);
        }
        for (Site city : cities) {
            if (under != null) {
                under.enter(city);
            }
            new StreetBuilder(city, canvas).build();
        }
        if (under != null) {
            under.enter(cities.isEmpty() ? null : cities.getFirst());
        }
        List<RoadBuilder> built = new ArrayList<>();
        for (Highway road : roads) {
            built.add(highway(road, intact));
        }
        for (Town town : towns) {
            Road road = planner.roadTo(town);
            if (road != null) {
                built.add(countryRoads.get(Place.of(town.place(), intact), () -> RoadBuilder.country(seed, sea, planner, town, road,
                        highway(town.access().highway(), intact), intact)));
            }
        }
        for (RoadBuilder road : built) {
            road.build(canvas, cities);
        }
        for (RoadBuilder road : built) {
            road.dress(canvas, cities);
        }
        for (Site city : cities) {
            if (under != null) {
                under.enter(city);
                city.ceiling.build(under);
            }
            city.props.build(canvas);
            city.subway.build(canvas);
        }
    }

    private RoadBuilder highway(Highway road, boolean intact) {
        return highways.get(new Link(Place.of(road.from(), intact), Place.of(road.to(), intact)),
                () -> RoadBuilder.highway(seed, sea, planner, road, intact));
    }

    private Site site(Town town, boolean intact) {
        return towns.get(Place.of(town.place(), intact), () -> new Site(seed, planner.layout(town),
                stock.palettes.get(town.place().identity().material().id()), stock.worn, stock.designs, intact));
    }

    private Site site(City city, boolean intact) {
        return sites.get(Place.of(city, intact), () -> new Site(seed, planner.layout(city),
                stock.palettes.get(city.identity().material().id()), stock.worn, stock.designs, intact));
    }
}
