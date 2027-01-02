package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.BrokenCity;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.GreatSite;
import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.planner.Highway;
import io.github.trentmkelly.abandonedcities.planner.Memo;
import io.github.trentmkelly.abandonedcities.planner.Outpost;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.Road;
import io.github.trentmkelly.abandonedcities.planner.SunkenCity;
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

    private static final String DEEP = "deep/";
    /** What sunken cities are made of. They are so rare that most worlds never load it. */
    private static final Memo<String, SunkenSite.Stock> SUNKEN_STOCK = new Memo<>(2);

    private static final String HIDDEN = "hidden/";
    private static final Memo<String, HiddenSite.Stock> HIDDEN_STOCK = new Memo<>(2);

    private static final String END = "end/";
    private static final Memo<String, BrokenLayout.Stock> BROKEN_STOCK = new Memo<>(2);

    private static final String SITE = "site/";
    private static final Memo<String, GreatWorks.Stock> SITE_STOCK = new Memo<>(2);

    /** Cities and highways hold a lot of data, so they are remembered by where they are. */
    private record Place(int cellX, int cellZ, boolean town, int damage) {

        static Place of(City city, int damage) {
            return new Place(city.cellX(), city.cellZ(), city.isTown(), damage);
        }
    }

    private record Link(Place from, Place to) {
    }

    private record SunkenPlace(SunkenCity city, int damage) {
    }

    private record SitePlace(int x, int z, int damage) {
    }

    private record HiddenPlace(HiddenCity city, Mood mood) {
    }

    private final long seed;
    private final Planner planner;
    private final int sea;
    private final Stock stock;
    private final Memo<Place, Site> sites = new Memo<>(12);
    private final Memo<Place, Site> towns = new Memo<>(12);
    private final Memo<SunkenPlace, SunkenSite> sunken = new Memo<>(8);
    private final Memo<HiddenPlace, HiddenSite> hidden = new Memo<>(8);
    private final Memo<HiddenPlace, HiddenRail> links = new Memo<>(8);
    private final Memo<SitePlace, GreatWorks> works = new Memo<>(8);
    private final Memo<BrokenCity, BrokenSite> broken = new Memo<>(4);
    private final Memo<Link, RoadBuilder> highways = new Memo<>(64);
    private final Memo<Place, RoadBuilder> countryRoads = new Memo<>(64);

    public WorldBuilder(long seed, Planner planner, int seaLevel) {
        this.seed = seed;
        this.planner = planner;
        this.sea = seaLevel;
        this.stock = STOCKS.get(planner.realm(), () -> new Stock(planner.realm()));
    }

    /** The same without any mob spawners. */
    void build(Supplier<Canvas> chunk, int minX, int minZ, Mood mood) {
        build(chunk, minX, minZ, mood, 0);
    }

    /**
     * Builds this chunk's part of any city, town or road. The canvas is only asked for if there is something to build.
     *
     * @param mood      how much of them is broken. The streets and buildings are the same either way
     * @param spawners  how many mob spawners a building of ordinary size has. There are none in the sea, below the ground and in the End
     */
    public void build(Supplier<Canvas> chunk, int minX, int minZ, Mood mood, int spawners) {
        int damage = mood.damage();
        if (planner.realm() == Realm.END) {
            planner.brokenTouching(minX, minZ, minX + 15, minZ + 15).forEach(city -> broken(city).build(chunk.get(), mood.intact() ? BrokenSite.WHOLE : 0));
            return;
        }
        List<Site> cities = new ArrayList<>();
        planner.citiesTouching(minX, minZ, minX + 15, minZ + 15).forEach(city -> cities.add(site(city, damage)));
        List<Highway> roads = planner.highwaysNear(minX, minZ, minX + 15, minZ + 15);
        List<Town> towns = planner.townsTouching(minX, minZ, minX + 15, minZ + 15);
        for (Town town : towns) {
            if (Math.max(Math.abs(town.x() - minX - 8), Math.abs(town.z() - minZ - 8)) < town.reach() + 16) {
                cities.add(site(town, damage));
            }
        }
        List<SunkenCity> deep = planner.sunkenTouching(minX, minZ, minX + 15, minZ + 15);
        List<HiddenCity> below = planner.hiddenTouching(minX, minZ, minX + 15, minZ + 15);
        List<HiddenRail> links = new ArrayList<>();
        for (HiddenCity city : planner.hiddenLinkedNear(minX, minZ, minX + 15, minZ + 15)) {
            HiddenRail link = link(city, mood);
            if (link != null) {
                links.add(link);
            }
        }
        List<GreatSite> great = planner.sitesTouching(minX, minZ, minX + 15, minZ + 15);
        if (great.isEmpty() && cities.isEmpty() && roads.isEmpty() && towns.isEmpty() && deep.isEmpty() && below.isEmpty() && links.isEmpty()) {
            return;
        }
        Canvas canvas = chunk.get();
        for (SunkenCity city : deep) {
            sunken(city, damage).build(canvas);
        }
        for (HiddenCity city : below) {
            hidden(city, mood).build(canvas);
        }
        for (GreatSite site : great) {
            works(site, damage).build(canvas);
        }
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
            built.add(highway(road, damage));
        }
        for (Town town : towns) {
            Road road = planner.roadTo(town);
            if (road != null) {
                built.add(countryRoads.get(Place.of(town.place(), damage), () -> RoadBuilder.country(seed, sea, planner, town, road,
                        highway(town.access().highway(), damage), town.isInhabited() ? Mood.WHOLE : damage)));
            }
        }
        for (RoadBuilder road : built) {
            road.build(canvas, cities);
        }
        for (RoadBuilder road : built) {
            road.dress(canvas, cities);
        }
        for (RoadBuilder road : built) {
            road.settle(canvas);
        }
        for (Site city : cities) {
            if (under != null) {
                under.enter(city);
                city.ceiling.build(under);
            }
            city.props.build(canvas);
            city.subway.build(canvas);
        }
        for (HiddenRail link : links) {
            link.build(canvas);
        }
        if (spawners > 0) {
            for (GreatSite site : great) {
                works(site, damage).addSpawners(canvas, spawners);
            }
            for (Site city : cities) {
                city.addSpawners(canvas, spawners);
            }
        }
    }

    private GreatWorks works(GreatSite site, int damage) {
        GreatWorks.Stock shared = SITE_STOCK.get(SITE, () -> GreatWorks.Stock.of(stock.palettes, stock.worn));
        return works.get(new SitePlace(site.x(), site.z(), damage), () -> new GreatWorks(site, shared, (x, z) -> (int) Math.round(planner.heightAt(x, z)) + 1, sea, damage));
    }

    private static SunkenSite.Stock sunkenStock() {
        return SUNKEN_STOCK.get(DEEP, () -> new SunkenSite.Stock(Palette.in(DEEP), Palette.wornIn(DEEP), Design.in(List.of(DEEP))));
    }

    /** A city of the End, whatever state it is in. Not cheap the first time. */
    public BrokenSite broken(BrokenCity city) {
        BrokenLayout.Stock stock = BROKEN_STOCK.get(END, () -> new BrokenLayout.Stock(Palette.in(END), Palette.wornIn(END), Design.in(List.of(END))));
        return broken.get(city, () -> new BrokenSite(city, planner.islands(), stock, sunkenStock()));
    }

    SunkenSite sunken(SunkenCity city, int damage) {
        SunkenSite.Stock stock = sunkenStock();
        return sunken.get(new SunkenPlace(city, damage), () -> new SunkenSite(city, stock, sea, damage));
    }

    /** A hidden city as it is found in this mood. Not cheap the first time. */
    public HiddenSite hidden(HiddenCity city, Mood mood) {
        HiddenSite.Stock stock = HIDDEN_STOCK.get(HIDDEN, () -> new HiddenSite.Stock(Palette.in(HIDDEN), Palette.wornIn(HIDDEN), Design.in(List.of(HIDDEN))));
        return hidden.get(new HiddenPlace(city, mood), () -> new HiddenSite(city, stock, mood));
    }

    /** The railway between a hidden city and the one above, or null if there is none. */
    HiddenRail link(HiddenCity city, Mood mood) {
        return links.get(new HiddenPlace(city, mood), () -> HiddenRail.lay(city, hidden(city, mood), site(city.host(), mood.damage()), mood));
    }

    /** Whether the railway to a hidden city passes this close by. */
    public boolean isBesideHiddenLine(int x, int y, int z, int room, Mood mood) {
        return planner.hiddenLinkedNear(x - room, z - room, x + room, z + room).stream().map(city -> link(city, mood)).anyMatch(line -> line != null && line.isWithin(x, y, z, room));
    }

    RoadBuilder highway(Highway road, int damage) {
        return highways.get(new Link(Place.of(road.from(), damage), Place.of(road.to(), damage)),
                () -> RoadBuilder.highway(seed, sea, planner, road, damage, damage == Mood.WHOLE || !planner.realm().hasTowns ? null : built -> camps(road, built)));
    }

    /** Outposts are built from what the closest city was made of. */
    private List<Camp> camps(Highway highway, RoadBuilder road) {
        List<Camp> camps = new ArrayList<>();
        for (Outpost outpost : planner.outpostsOn(highway)) {
            boolean first = Math.hypot(highway.from().x() - outpost.x(), highway.from().z() - outpost.z())
                    < Math.hypot(highway.to().x() - outpost.x(), highway.to().z() - outpost.z());
            City near = first ? highway.from() : highway.to();
            Palette palette = stock.palettes.get(near.identity().material().id());
            Rand rand = Rand.at(outpost.luck(), "camp", 0, 0);
            Skin skin = new Skin(palette, Skin.walls(palette, rand.nextInt(1 << 20)));
            Decay kept = new Decay(outpost.luck(), near.identity().ending(), stock.worn, Mood.WHOLE);
            if (outpost.kind() == Outpost.Kind.BRIDGE) {
                List<Design> huts = stock.designs.getOrDefault(outpost.holder() == Outpost.Holder.PILLAGERS ? "pillager_hut" : "villager_hut", List.of());
                camps.add(new BridgeVillage(outpost, road, planner, huts, skin, kept));
            } else {
                List<Design> wrecks = stock.designs.getOrDefault("roadblock", List.of()).stream().filter(design -> holder(design) == outpost.holder()).toList();
                if (!wrecks.isEmpty()) {
                    double middle = (outpost.from() + outpost.to()) / 2;
                    camps.add(new Roadblock(outpost, wrecks.get(rand.nextInt(wrecks.size())), skin, kept, road.heightAt(middle), road.isEastWest(middle)));
                }
            }
        }
        return List.copyOf(camps);
    }

    private static Outpost.Holder holder(Design design) {
        return design.houses("pillager") ? Outpost.Holder.PILLAGERS : design.houses("villager") ? Outpost.Holder.VILLAGERS : Outpost.Holder.NOBODY;
    }

    private Site site(Town town, int damage) {
        // Where people stayed, everything was looked after
        return towns.get(Place.of(town.place(), damage), () -> {
            Site site = new Site(seed, planner.layout(town), stock.palettes.get(town.place().identity().material().id()), stock.worn, stock.designs,
                    town.isInhabited() ? Mood.WHOLE : damage);
            return damage != Mood.WHOLE && town.isInhabited() ? site.settledBy(new Survivors(site, planner.roadTo(town))) : site;
        });
    }

    Site site(City city, int damage) {
        return sites.get(Place.of(city, damage), () -> new Site(seed, planner.layout(city),
                stock.palettes.get(city.identity().material().id()), stock.worn, stock.designs, damage));
    }
}
