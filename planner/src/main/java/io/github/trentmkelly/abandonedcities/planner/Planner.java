package io.github.trentmkelly.abandonedcities.planner;

import java.util.ArrayList;
import java.util.List;

/**
 * Plans the whole world, one question at a time. Every answer depends only on the seed, the options and the
 * land nearby, so chunks can be generated in any order and on any thread.
 */
public final class Planner {

    private static final int SITE_TRIES = 14;
    /** How far apart, in cells, two cities can be and still share a highway. */
    private static final int LINK_CELLS = 2;

    private record Cell(int x, int z) {
    }

    private record Link(Cell from, Cell to) {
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
    private final Memo<Cell, Road> townRoads = new Memo<>(2048);
    private final Memo<Cell, CityPlan> plans = new Memo<>(32);
    private final Memo<Cell, Cavern> caverns = new Memo<>(32);
    private final Memo<Cell, CityLayout> layouts = new Memo<>(12);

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

    private static int reach(int radius) {
        return radius * CityPlan.REACH_PERCENT / 100 + 64;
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

    /** The minor road joining a town to the nearest highway or city, or null if it was cut off. */
    public Road roadTo(Town town) {
        return townRoads.get(new Cell(town.cellX(), town.cellZ()), () -> {
            int reach = options.citySpacing() / 2;
            int targetX = 0;
            int targetZ = 0;
            double best = reach;
            for (Highway highway : highwaysNear(town.x() - reach, town.z() - reach, town.x() + reach, town.z() + reach)) {
                for (Road.Point point : highway.road().points()) {
                    double distance = Math.hypot((double) point.x() - town.x(), (double) point.z() - town.z());
                    if (point.kind() == Road.Kind.GROUND && distance < best) {
                        best = distance;
                        targetX = point.x();
                        targetZ = point.z();
                    }
                }
            }
            return best < reach ? routes.find(town.x(), town.z(), targetX, targetZ) : null;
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
            LotMap lots = new LotPlanner(seed, plan, streets, highwaysOf(city), cavern).plan();
            return new CityLayout(plan, streets, lots, new SubwayPlanner(seed, plan, streets, catalog).plan(), cavern);
        });
    }

    /** The hollow a city stands in, or null for cities under the open sky. */
    public Cavern cavern(City city) {
        return realm() != Realm.NETHER ? null : caverns.get(new Cell(city.cellX(), city.cellZ()), () -> new Cavern(seed, plan(city)));
    }

    private City cityAt(int cellX, int cellZ) {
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
            return new City(cellX, cellZ, spot[0], spot[1], (int) radius, site, identity);
        });
    }

    private Town townAt(int cellX, int cellZ) {
        return towns.get(new Cell(cellX, cellZ), () -> {
            Rand rand = Rand.at(seed, "town", cellX, cellZ);
            if (!rand.chance(options.townChance())) {
                return null;
            }
            int[] spot = bestSpot(rand, cellX, cellZ, options.townSpacing(), 0.4);
            if (spot == null) {
                return null;
            }
            int reach = options.maxCityRadius() * 2 + 300;
            for (City city : citiesIn(spot[0] - reach, spot[1] - reach, spot[0] + reach, spot[1] + reach)) {
                if (Math.hypot((double) city.x() - spot[0], (double) city.z() - spot[1]) < city.radius() + 350) {
                    return null;
                }
            }
            String name = Identity.name(rand, catalog.nameParts(), catalog.nameParts().townPatterns());
            return new Town(cellX, cellZ, spot[0], spot[1], (int) rand.between(50, 120), name);
        });
    }

    /** Looks at several spots in the cell and settles where people would have: dry, fairly level, near water. */
    private int[] bestSpot(Rand rand, int cellX, int cellZ, int size, double spread) {
        int[] best = null;
        double bestScore = 0;
        for (int i = 0; i < SITE_TRIES; i++) {
            int x = (int) ((cellX + 0.5 + rand.between(-spread, spread)) * size);
            int z = (int) ((cellZ + 0.5 + rand.between(-spread, spread)) * size);
            double taste = rand.between(0, 0.5);
            double height = terrain.height(x, z);
            if (height < terrain.seaLevel() + 1) {
                continue;
            }
            SiteSurvey site = SiteSurvey.of(terrain, x, z);
            double score = 1 + taste
                    + (site.nearWater() > 0.03 ? 0.6 : 0)
                    - Math.max(0, site.nearWater() - 0.3) * 2.2
                    - Math.max(0, site.sea() - 0.5) * 3
                    - site.relief() / 32
                    - Math.max(0, site.elevation() - 70) / 90;
            if (score > bestScore) {
                bestScore = score;
                best = new int[]{x, z};
            }
        }
        return best;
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
