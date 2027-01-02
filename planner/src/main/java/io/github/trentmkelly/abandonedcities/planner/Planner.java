package io.github.trentmkelly.abandonedcities.planner;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/**
 * Plans the whole world, one question at a time. Every answer depends only on the seed, the options and the
 * land nearby, so chunks can be generated in any order and on any thread.
 */
public final class Planner {

    private static final int SITE_TRIES = 14;
    /** How far apart, in cells, two cities can be and still share a highway. */
    private static final int LINK_CELLS = 2;
    /** How much likelier a town is where a highway passes, so that travellers see one now and then. */
    private static final double TRAFFIC = 1.65;
    /** Longest way from a town to its highway, as the crow flies. */
    private static final int LONGEST_ROAD = 900;
    /** Roads shorter than this just bend towards the highway. Longer ones look for a good way through the land. */
    private static final int SHORT_ROAD = 260;
    /** Share of the towns in which people still live. */
    private static final double INHABITED = 0.2;

    private record Cell(int x, int z) {
    }

    private record Link(Cell from, Cell to) {
    }

    /** A place on a highway. */
    private record Spot(Highway highway, int point, double distance) {

        Road.Point at() {
            return highway.road().points().get(point);
        }
    }

    private final long seed;
    private final Terrain terrain;
    private final WorldOptions options;
    private final Catalog catalog;
    private final RouteFinder routes;

    private final Memo<Cell, City> cities = new Memo<>(4096);
    private final Memo<Cell, Town> towns = new Memo<>(4096);
    private final Memo<Link, Highway> highways = new Memo<>(4096);
    private final Memo<Cell, List<Highway>> networks = new Memo<>(4096);
    private final Memo<Link, List<Outpost>> outposts = new Memo<>(2048);
    private final Memo<Cell, Road> townRoads = new Memo<>(2048);
    private final Memo<Cell, SunkenCity> sunken = new Memo<>(256);
    private final Memo<Cell, HiddenCity> hidden = new Memo<>(256);
    private final Memo<Cell, GreatSite> greatSites = new Memo<>(1024);
    private final Memo<Cell, GreatSite> linedSites = new Memo<>(1024);
    private final Memo<Cell, BrokenCity> broken = new Memo<>(256);
    private final Memo<Cell, CityPlan> plans = new Memo<>(32);
    private final Memo<Cell, Cavern> caverns = new Memo<>(32);
    private final Memo<Cell, CityLayout> layouts = new Memo<>(12);
    private final Memo<Cell, TownPlanner.Draft> townDrafts = new Memo<>(48);
    private final Memo<Cell, CityLayout> townLayouts = new Memo<>(24);

    public Planner(long seed, Terrain terrain, WorldOptions options, Catalog catalog) {
        this.seed = seed;
        this.terrain = terrain;
        this.options = options;
        this.catalog = catalog;
        this.routes = new RouteFinder(seed, terrain);
    }

    public Realm realm() {
        return catalog.realm();
    }

    /** Rough height of the land, before anything was built on it. */
    public double heightAt(int x, int z) {
        return terrain.height(x, z);
    }

    public int citySpacing() {
        return options.citySpacing();
    }

    public int seaLevel() {
        return terrain.seaLevel();
    }

    /** All cities whose centre lies in the area. */
    public List<City> citiesIn(int minX, int minZ, int maxX, int maxZ) {
        List<City> found = new ArrayList<>();
        int size = options.citySpacing();
        for (int cx = Math.floorDiv(minX, size); cx <= Math.floorDiv(maxX, size); cx++) {
            for (int cz = Math.floorDiv(minZ, size); cz <= Math.floorDiv(maxZ, size); cz++) {
                City city = cityAt(cx, cz);
                if (city != null && within(city.x(), city.z(), minX, minZ, maxX, maxZ)) {
                    found.add(city);
                }
            }
        }
        return found;
    }

    /** All cities whose streets or outskirts could reach into the area. */
    public List<City> citiesTouching(int minX, int minZ, int maxX, int maxZ) {
        int most = reach(options.maxCityRadius() * 2);
        List<City> found = new ArrayList<>(citiesIn(minX - most, minZ - most, maxX + most, maxZ + most));
        found.removeIf(city -> {
            int reach = reach(city.radius());
            return !within(city.x(), city.z(), minX - reach, minZ - reach, maxX + reach, maxZ + reach);
        });
        return found;
    }

    static int reach(int radius) {
        return radius * CityPlan.REACH_PERCENT / 100 + 64;
    }

    /** All sunken cities of which some part could lie in the area. */
    public List<SunkenCity> sunkenTouching(int minX, int minZ, int maxX, int maxZ) {
        int size = options.sunkenSpacing();
        if (size == 0) {
            return List.of();
        }
        int reach = SunkenCity.REACH;
        List<SunkenCity> found = new ArrayList<>();
        for (int cx = Math.floorDiv(minX - reach, size); cx <= Math.floorDiv(maxX + reach, size); cx++) {
            for (int cz = Math.floorDiv(minZ - reach, size); cz <= Math.floorDiv(maxZ + reach, size); cz++) {
                int cellX = cx;
                int cellZ = cz;
                SunkenCity city = sunken.get(new Cell(cx, cz), () -> new SunkenPlanner(seed, terrain, size).find(cellX, cellZ));
                if (city != null && city.touches(minX, minZ, maxX, maxZ)) {
                    found.add(city);
                }
            }
        }
        return found;
    }

    /** All great sites of which some part could lie in the area, with the land that was shaped for them. */
    public List<GreatSite> sitesTouching(int minX, int minZ, int maxX, int maxZ) {
        return sites(minX, minZ, maxX, maxZ, true);
    }

    List<GreatSite> sitesWithoutLines(int minX, int minZ, int maxX, int maxZ) {
        return sites(minX, minZ, maxX, maxZ, false);
    }

    private GreatSite siteAt(int cellX, int cellZ) {
        return greatSites.get(new Cell(cellX, cellZ), () -> new GreatSitePlanner(seed, terrain, this, catalog, options.siteSpacing()).find(cellX, cellZ));
    }

    private List<GreatSite> sites(int minX, int minZ, int maxX, int maxZ, boolean lines) {
        int size = options.siteSpacing();
        if (size == 0 || realm() != Realm.OVERWORLD) {
            return List.of();
        }
        int reach = lines ? LinePlanner.LONGEST + GreatSite.furthest() : GreatSite.furthest();
        List<GreatSite> found = new ArrayList<>();
        for (int cx = Math.floorDiv(minX - reach, size); cx <= Math.floorDiv(maxX + reach, size); cx++) {
            for (int cz = Math.floorDiv(minZ - reach, size); cz <= Math.floorDiv(maxZ + reach, size); cz++) {
                GreatSite site = siteAt(cx, cz);
                if (lines && site != null && site.kind() == GreatSite.Kind.POWER_STATION) {
                    GreatSite bare = site;
                    site = linedSites.get(new Cell(cx, cz), () -> bare.with(new LinePlanner(this, bare).plan()));
                }
                if (site != null && site.touches(minX, minZ, maxX, maxZ)) {
                    found.add(site);
                }
            }
        }
        return found;
    }

    /** All cities of the End of which some part could lie in the area. */
    public List<BrokenCity> brokenTouching(int minX, int minZ, int maxX, int maxZ) {
        if (!(terrain instanceof Islands land)) {
            return List.of();
        }
        int size = options.citySpacing();
        int reach = BrokenCity.REACH;
        List<BrokenCity> found = new ArrayList<>();
        for (int cx = Math.floorDiv(minX - reach, size); cx <= Math.floorDiv(maxX + reach, size); cx++) {
            for (int cz = Math.floorDiv(minZ - reach, size); cz <= Math.floorDiv(maxZ + reach, size); cz++) {
                int cellX = cx;
                int cellZ = cz;
                BrokenCity city = broken.get(new Cell(cx, cz), () -> new BrokenPlanner(seed, land, size).find(cellX, cellZ));
                if (city != null && city.touches(minX, minZ, maxX, maxZ)) {
                    found.add(city);
                }
            }
        }
        return found;
    }

    /** The land of the End, or null anywhere else. */
    public Islands islands() {
        return terrain instanceof Islands land ? land : null;
    }

    /** All hidden cities of which some part could lie in the area. */
    public List<HiddenCity> hiddenTouching(int minX, int minZ, int maxX, int maxZ) {
        return hiddenAround(minX, minZ, maxX, maxZ, HiddenPlanner.furthest(options.maxCityRadius() * 2) + HiddenCity.REACH).stream()
                .filter(city -> city.touches(minX, minZ, maxX, maxZ)).toList();
    }

    /** All hidden cities whose railway could pass through the area on its way to the city above. */
    public List<HiddenCity> hiddenLinkedNear(int minX, int minZ, int maxX, int maxZ) {
        return hiddenAround(minX, minZ, maxX, maxZ, HiddenPlanner.furthest(options.maxCityRadius() * 2) + reach(options.maxCityRadius() * 2)).stream()
                .filter(city -> {
                    // It may begin at any station of the city above
                    City host = city.host();
                    int around = reach(host.radius());
                    int below = HiddenCity.REACH;
                    return Math.max(city.x() + below, host.x() + around) >= minX && Math.min(city.x() - below, host.x() - around) <= maxX
                            && Math.max(city.z() + below, host.z() + around) >= minZ && Math.min(city.z() - below, host.z() - around) <= maxZ;
                }).toList();
    }

    private List<HiddenCity> hiddenAround(int minX, int minZ, int maxX, int maxZ, int reach) {
        int size = options.hiddenSpacing();
        List<HiddenCity> found = new ArrayList<>();
        for (int cx = Math.floorDiv(minX - reach, Math.max(1, size)); size > 0 && cx <= Math.floorDiv(maxX + reach, size); cx++) {
            for (int cz = Math.floorDiv(minZ - reach, size); cz <= Math.floorDiv(maxZ + reach, size); cz++) {
                int cellX = cx;
                int cellZ = cz;
                HiddenCity city = hidden.get(new Cell(cx, cz), () -> new HiddenPlanner(seed, terrain, this).find(cellX, cellZ, size));
                if (city != null) {
                    found.add(city);
                }
            }
        }
        return found;
    }

    /** All towns whose centre lies in the area. */
    public List<Town> townsIn(int minX, int minZ, int maxX, int maxZ) {
        List<Town> found = new ArrayList<>();
        int size = options.townSpacing();
        for (int cx = Math.floorDiv(minX, size); cx <= Math.floorDiv(maxX, size); cx++) {
            for (int cz = Math.floorDiv(minZ, size); cz <= Math.floorDiv(maxZ, size); cz++) {
                Town town = townAt(cx, cz);
                if (town != null && within(town.x(), town.z(), minX, minZ, maxX, maxZ)) {
                    found.add(town);
                }
            }
        }
        return found;
    }

    /** All highways that could pass through the area. */
    public List<Highway> highwaysNear(int minX, int minZ, int maxX, int maxZ) {
        List<Highway> found = new ArrayList<>();
        int size = options.citySpacing();
        int reach = LINK_CELLS + 1;
        for (int cx = Math.floorDiv(minX, size) - reach; cx <= Math.floorDiv(maxX, size) + reach; cx++) {
            for (int cz = Math.floorDiv(minZ, size) - reach; cz <= Math.floorDiv(maxZ, size) + reach; cz++) {
                City city = cityAt(cx, cz);
                if (city != null) {
                    for (Highway highway : highwaysOf(city)) {
                        // Each highway is seen from both ends; keep it once
                        if (highway.from().equals(city)) {
                            found.add(highway);
                        }
                    }
                }
            }
        }
        return found;
    }

    public List<Highway> highwaysOf(City city) {
        return networks.get(new Cell(city.cellX(), city.cellZ()), () -> {
            List<Highway> found = new ArrayList<>();
            for (City other : around(city, LINK_CELLS)) {
                if (linked(city, other)) {
                    boolean first = City.compare(city, other) < 0;
                    Highway highway = highway(first ? city : other, first ? other : city);
                    if (highway != null) {
                        found.add(highway);
                    }
                }
            }
            return List.copyOf(found);
        });
    }

    /** All towns whose streets, fields or road could reach into the area. */
    public List<Town> townsTouching(int minX, int minZ, int maxX, int maxZ) {
        if (!realm().hasTowns) {
            return List.of();
        }
        int most = LONGEST_ROAD + 500;
        List<Town> found = new ArrayList<>(townsIn(minX - most, minZ - most, maxX + most, maxZ + most));
        found.removeIf(town -> {
            // Roads never stray further from the straight line than this
            int reach = town.reach() + 32;
            int joinX = town.x();
            int joinZ = town.z();
            if (town.access().highway() != null) {
                Road.Point join = town.access().highway().road().points().get(town.access().point());
                joinX = join.x();
                joinZ = join.z();
                reach = Math.max(reach, (int) (Math.hypot(joinX - town.x(), joinZ - town.z()) * 0.3) + 432);
            }
            return Math.max(town.x(), joinX) + reach < minX || Math.min(town.x(), joinX) - reach > maxX
                    || Math.max(town.z(), joinZ) + reach < minZ || Math.min(town.z(), joinZ) - reach > maxZ;
        });
        return found;
    }

    /** True if a highway or country road comes this close. */
    public boolean isRoadWithin(int x, int z, int distance) {
        List<Road> roads = new ArrayList<>();
        highwaysNear(x, z, x, z).forEach(highway -> roads.add(highway.road()));
        townsTouching(x, z, x, z).stream().map(this::roadTo).filter(Objects::nonNull).forEach(roads::add);
        for (Road road : roads) {
            for (int i = 1; i < road.points().size(); i++) {
                Road.Point a = road.points().get(i - 1);
                Road.Point b = road.points().get(i);
                double dx = b.x() - a.x();
                double dz = b.z() - a.z();
                double t = Math.clamp(((x - a.x()) * dx + (z - a.z()) * dz) / Math.max(1, dx * dx + dz * dz), 0.0, 1.0);
                if (Math.hypot(a.x() + dx * t - x, a.z() + dz * t - z) < distance) {
                    return true;
                }
            }
        }
        return false;
    }

    /** What people built on this highway after the cities fell. */
    public List<Outpost> outpostsOn(Highway highway) {
        if (!realm().hasTowns || !options.villagerOutposts() && !options.pillagerOutposts()) {
            return List.of();
        }
        return outposts.get(new Link(new Cell(highway.from().cellX(), highway.from().cellZ()), new Cell(highway.to().cellX(), highway.to().cellZ())),
                () -> new OutpostPlanner(seed, terrain, options, highway, townsAround(highway)).plan());
    }

    /** The towns whose road joins this highway. */
    public List<Town> townsOn(Highway highway) {
        List<Town> found = new ArrayList<>(townsAround(highway));
        found.removeIf(town -> {
            Highway joined = town.access().highway();
            return joined == null || City.compare(joined.from(), highway.from()) != 0 || City.compare(joined.to(), highway.to()) != 0;
        });
        return found;
    }

    private List<Town> townsAround(Highway highway) {
        List<Road.Point> points = highway.road().points();
        int minX = points.stream().mapToInt(Road.Point::x).min().orElseThrow();
        int maxX = points.stream().mapToInt(Road.Point::x).max().orElseThrow();
        int minZ = points.stream().mapToInt(Road.Point::z).min().orElseThrow();
        int maxZ = points.stream().mapToInt(Road.Point::z).max().orElseThrow();
        return townsIn(minX - LONGEST_ROAD, minZ - LONGEST_ROAD, maxX + LONGEST_ROAD, maxZ + LONGEST_ROAD);
    }

    /** The minor road from the end of a town's main street to the highway, or null if none was ever built. */
    public Road roadTo(Town town) {
        if (town.access().highway() == null) {
            return null;
        }
        return townRoads.get(new Cell(town.place().cellX(), town.place().cellZ()), () -> {
            Road.Point join = town.access().highway().road().points().get(town.access().point());
            double distance = Math.hypot((double) join.x() - town.gateX(), (double) join.z() - town.gateZ());
            return distance < SHORT_ROAD
                    ? routes.lane(town.gateX(), town.gateZ(), town.access().dirX(), town.access().dirZ(), join.x(), join.z())
                    : routes.find(town.gateX(), town.gateZ(), join.x(), join.z());
        });
    }

    private TownPlanner.Draft draft(Town town) {
        return townDrafts.get(new Cell(town.place().cellX(), town.place().cellZ()),
                () -> new TownPlanner(seed, terrain, catalog, town, passing(town)).plan());
    }

    /** Roads that run past or into a town, which it has to leave alone. */
    private List<Street> passing(Town town) {
        int reach = town.reach() + 64;
        List<Street> roads = new ArrayList<>();
        for (Highway highway : highwaysNear(town.x() - reach, town.z() - reach, town.x() + reach, town.z() + reach)) {
            List<Road.Point> points = highway.road().points().stream()
                    .filter(point -> Math.hypot((double) point.x() - town.x(), (double) point.z() - town.z()) < reach * 1.5).toList();
            if (points.size() > 1) {
                roads.add(LotPlanner.line(Street.Kind.HIGHWAY, points));
            }
        }
        Road own = roadTo(town);
        if (own != null) {
            roads.add(LotPlanner.line(Street.Kind.STREET, own.points()));
        }
        return roads;
    }

    public CityPlan plan(Town town) {
        return draft(town).plan();
    }

    public CityLayout layout(Town town) {
        return townLayouts.get(new Cell(town.place().cellX(), town.place().cellZ()), () -> {
            TownPlanner.Draft draft = draft(town);
            LotMap lots = new LotPlanner(seed, draft.plan(), draft.streets(), passing(town), null).plan();
            return new CityLayout(draft.plan(), draft.streets(), lots, Subway.NONE, null);
        });
    }

    public CityPlan plan(City city) {
        return plans.get(new Cell(city.cellX(), city.cellZ()),
                () -> new CityPlanner(seed, terrain, catalog).plan(city, highwaysOf(city)));
    }

    /** The full street map of a city. Much more work than {@link #plan}, so ask only when building there. */
    public CityLayout layout(City city) {
        return layouts.get(new Cell(city.cellX(), city.cellZ()), () -> {
            CityPlan plan = plan(city);
            List<Street> streets = new StreetPlanner(seed, plan, highwaysOf(city)).plan();
            Cavern cavern = cavern(city);
            LotMap lots = new LotPlanner(seed, plan, streets, LotPlanner.beyond(plan, highwaysOf(city)), cavern).plan();
            return new CityLayout(plan, streets, lots, new SubwayPlanner(seed, plan, streets, catalog).plan(), cavern);
        });
    }

    /** The hollow a city stands in, or null for cities under the open sky. */
    public Cavern cavern(City city) {
        return realm() != Realm.NETHER ? null : caverns.get(new Cell(city.cellX(), city.cellZ()), () -> new Cavern(seed, plan(city)));
    }

    private City cityAt(int cellX, int cellZ) {
        if (realm() == Realm.END) {
            return null;
        }
        return cities.get(new Cell(cellX, cellZ), () -> {
            Rand rand = Rand.at(seed, "city", cellX, cellZ);
            if (!rand.chance(options.cityChance())) {
                return null;
            }
            int[] spot = bestSpot(rand, cellX, cellZ, options.citySpacing(), 0.36);
            if (spot == null) {
                return null;
            }
            SiteSurvey site = SiteSurvey.of(terrain, spot[0], spot[1]);
            Identity identity = Identity.choose(rand, catalog, site);
            // Squaring makes big cities the exception
            double roll = Math.pow(rand.nextDouble(), 1.6);
            double radius = options.minCityRadius() + roll * (options.maxCityRadius() - options.minCityRadius());
            radius *= identity.fortune().value("size", 1);
            if (identity.purpose().id().equals("capital")) {
                radius = Math.max(radius, options.maxCityRadius() * 0.8);
            }
            return new City(cellX, cellZ, spot[0], spot[1], (int) radius, site, identity, false);
        });
    }

    private Town townAt(int cellX, int cellZ) {
        return towns.get(new Cell(cellX, cellZ), () -> {
            Rand rand = Rand.at(seed, "town", cellX, cellZ);
            double luck = rand.nextDouble();
            if (!realm().hasTowns || luck > options.townChance() * TRAFFIC) {
                return null;
            }
            int radius = (int) rand.between(58, 125);
            int gate = (int) (radius * rand.between(0.7, 0.9));
            int[] spot = roadsideSpot(rand, cellX, cellZ, gate);
            boolean roadside = spot != null;
            if (spot == null && luck < options.townChance()) {
                spot = bestSpot(rand, cellX, cellZ, options.townSpacing(), 0.4);
            }
            if (spot == null) {
                return null;
            }
            City near = null;
            int reach = Math.max(options.citySpacing() * 3 / 2, options.maxCityRadius() * 2 + 300);
            for (City city : citiesIn(spot[0] - reach, spot[1] - reach, spot[0] + reach, spot[1] + reach)) {
                double distance = Math.hypot((double) city.x() - spot[0], (double) city.z() - spot[1]);
                if (distance < city.radius() * CityPlan.REACH_PERCENT / 100.0 + radius * 2 + 100) {
                    return null;
                }
                if (near == null || distance < Math.hypot((double) near.x() - spot[0], (double) near.z() - spot[1])) {
                    near = city;
                }
            }
            Spot join = closest(spot[0], spot[1], LONGEST_ROAD, true);
            Spot passing = closest(spot[0], spot[1], radius * 2, false);
            if (!roadside && passing != null && passing.distance < gate + 40) {
                return null;
            }
            Town.Access access = access(rand, spot[0], spot[1], gate, join);
            if (access == null) {
                return null;
            }
            SiteSurvey site = SiteSurvey.of(terrain, spot[0], spot[1]);
            Identity identity = Identity.forTown(rand, catalog, site, near == null ? null : near.identity(), roadside);
            // Too small a town has nothing to defend, and one that no road leads to is never found
            if (options.villagerOutposts() && radius > 70 && join != null && Rand.at(seed, "inhabited", cellX, cellZ).chance(INHABITED)) {
                identity = identity.endedBy(catalog.townEndings().getFirst());
            }
            return new Town(new City(cellX, cellZ, spot[0], spot[1], radius, site, identity, true), near, access);
        });
    }

    /** Points the main street towards the highway, or along the valley if none is close. Null if there is no room for one. */
    private Town.Access access(Rand rand, int x, int z, int gate, Spot join) {
        boolean eastWest;
        int sign = 1;
        if (join != null) {
            double dx = join.at().x() - x;
            double dz = join.at().z() - z;
            eastWest = Math.abs(dx) > Math.abs(dz);
            sign = (eastWest ? dx : dz) < 0 ? -1 : 1;
        } else {
            eastWest = TownPlanner.walk(terrain, x, z, 1, 0, gate) + TownPlanner.walk(terrain, x, z, -1, 0, gate) + rand.between(-12, 12)
                    > TownPlanner.walk(terrain, x, z, 0, 1, gate) + TownPlanner.walk(terrain, x, z, 0, -1, gate);
        }
        int dirX = eastWest ? sign : 0;
        int dirZ = eastWest ? 0 : sign;
        int reached = TownPlanner.walk(terrain, x, z, dirX, dirZ, gate);
        if (reached < 40) {
            return null;
        }
        return new Town.Access(dirX, dirZ, reached, join == null ? null : join.highway, join == null ? 0 : join.point);
    }

    /** A place just off a highway, on whichever side is better, or null if none passes through the cell. */
    private int[] roadsideSpot(Rand rand, int cellX, int cellZ, int gate) {
        int size = options.townSpacing();
        double reach = size * 0.42;
        double middleX = (cellX + 0.5) * size;
        double middleZ = (cellZ + 0.5) * size;
        List<Spot> open = new ArrayList<>();
        for (Highway highway : highwaysNear((int) (middleX - reach), (int) (middleZ - reach), (int) (middleX + reach), (int) (middleZ + reach))) {
            List<Road.Point> points = highway.road().points();
            for (int i = 2; i < points.size() - 2; i++) {
                Road.Point point = points.get(i);
                if (point.kind() == Road.Kind.GROUND && Math.abs(point.x() - middleX) < reach && Math.abs(point.z() - middleZ) < reach) {
                    open.add(new Spot(highway, i, 0));
                }
            }
        }
        int[] best = null;
        double bestScore = 0;
        for (int i = 0; i < SITE_TRIES && !open.isEmpty(); i++) {
            Spot spot = open.get(rand.nextInt(open.size()));
            List<Road.Point> points = spot.highway.road().points();
            Road.Point before = points.get(spot.point - 2);
            Road.Point after = points.get(spot.point + 2);
            double length = Math.max(1, Math.hypot((double) after.x() - before.x(), (double) after.z() - before.z()));
            double away = (gate + rand.between(48, 85)) * (rand.chance(0.5) ? 1 : -1);
            int x = (int) (spot.at().x() - (after.z() - before.z()) / length * away);
            int z = (int) (spot.at().z() + (after.x() - before.x()) / length * away);
            double score = appeal(rand, x, z);
            if (score > bestScore) {
                Spot nearest = closest(x, z, 1000, false);
                if (nearest != null && nearest.distance > gate + 30) {
                    bestScore = score;
                    best = new int[]{x, z};
                }
            }
        }
        return best;
    }

    /**
     * The closest point of any highway, or null.
     *
     * @param onGround  only where a road could join it, away from its ends
     */
    private Spot closest(int x, int z, int reach, boolean onGround) {
        Spot best = null;
        for (Highway highway : highwaysNear(x - reach, z - reach, x + reach, z + reach)) {
            List<Road.Point> points = highway.road().points();
            for (int i = 0; i < points.size(); i++) {
                Road.Point point = points.get(i);
                double distance = Math.hypot((double) point.x() - x, (double) point.z() - z);
                if (distance >= (best == null ? reach : best.distance)) {
                    continue;
                }
                boolean open = point.kind() == Road.Kind.GROUND && !inCity(highway.from(), point) && !inCity(highway.to(), point);
                if (!onGround || open) {
                    best = new Spot(highway, i, distance);
                }
            }
        }
        return best;
    }

    private static boolean inCity(City city, Road.Point point) {
        return Math.hypot((double) city.x() - point.x(), (double) city.z() - point.z()) < city.radius() * CityPlan.REACH_PERCENT / 100.0 + 40;
    }

    /** Looks at several spots in the cell and settles where people would have: dry, fairly level, near water. */
    private int[] bestSpot(Rand rand, int cellX, int cellZ, int size, double spread) {
        int[] best = null;
        double bestScore = 0;
        for (int i = 0; i < SITE_TRIES; i++) {
            int x = (int) ((cellX + 0.5 + rand.between(-spread, spread)) * size);
            int z = (int) ((cellZ + 0.5 + rand.between(-spread, spread)) * size);
            double score = appeal(rand, x, z);
            if (score > bestScore) {
                bestScore = score;
                best = new int[]{x, z};
            }
        }
        return best;
    }

    /** How good a place is to settle, 0 or less if it will not do. */
    private double appeal(Rand rand, int x, int z) {
        double taste = rand.between(0, 0.5);
        if (terrain.height(x, z) < terrain.seaLevel() + 1) {
            return 0;
        }
        SiteSurvey site = SiteSurvey.of(terrain, x, z);
        return 1 + taste
                + (site.nearWater() > 0.03 ? 0.6 : 0)
                - Math.max(0, site.nearWater() - 0.3) * 2.2
                - Math.max(0, site.sea() - 0.5) * 3
                - site.relief() / 32
                - Math.max(0, site.elevation() - 70) / 90;
    }

    /**
     * Two cities are linked unless a third is closer to both, which gives a sparse but connected-looking network.
     * With extra highways the third city only counts when it lies roughly between them.
     */
    private boolean linked(City a, City b) {
        double direct = a.distanceTo(b);
        for (City other : around(a, LINK_CELLS + 2)) {
            if (other.equals(b)) {
                continue;
            }
            double toA = a.distanceTo(other);
            double toB = b.distanceTo(other);
            boolean between = options.extraHighways() ? toA * toA + toB * toB < direct * direct
                    : Math.max(toA, toB) < direct;
            if (between) {
                return false;
            }
        }
        return true;
    }

    private Highway highway(City from, City to) {
        return highways.get(new Link(new Cell(from.cellX(), from.cellZ()), new Cell(to.cellX(), to.cellZ())), () -> {
            Road road = routes.find(from.x(), from.z(), to.x(), to.z());
            return road == null ? null : new Highway(from, to, road);
        });
    }

    private List<City> around(City city, int cells) {
        List<City> found = new ArrayList<>();
        for (int dx = -cells; dx <= cells; dx++) {
            for (int dz = -cells; dz <= cells; dz++) {
                City other = dx == 0 && dz == 0 ? null : cityAt(city.cellX() + dx, city.cellZ() + dz);
                if (other != null) {
                    found.add(other);
                }
            }
        }
        return found;
    }

    private static boolean within(int x, int z, int minX, int minZ, int maxX, int maxZ) {
        return x >= minX && x <= maxX && z >= minZ && z <= maxZ;
    }
}
