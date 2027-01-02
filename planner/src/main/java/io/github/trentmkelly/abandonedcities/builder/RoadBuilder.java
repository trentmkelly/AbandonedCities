package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityPlan;
import io.github.trentmkelly.abandonedcities.planner.Highway;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.Road;
import io.github.trentmkelly.abandonedcities.planner.Road.Kind;
import io.github.trentmkelly.abandonedcities.planner.Town;

import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import static io.github.trentmkelly.abandonedcities.builder.Decay.AIR;

/**
 * Roads through open country: highways between cities, and the narrow ones that join a town to them. They cut into
 * hills, stand on fill, and only leave the ground where they must.
 */
final class RoadBuilder {

    static final double HIGHWAY = 6.5;
    private static final double COUNTRY = 3.5;
    /** How far the land beside the road is shaped to meet it. */
    private static final double SHOULDER = 2.5;
    /** How far from the middle of a highway anything of a camp can be. */
    private static final int CAMP = 48;
    private static final int PIER_SPACING = 26;
    /** Over this many blocks, a street's sideways tilt levels out into the flat road. */
    private static final double UNTILT = 32;
    /** The steepest a country road gets, unless its ends are too close together for that. */
    private static final double COUNTRY_GRADE = 0.14;

    /** How high the surface of a street or road is. */
    interface Level {
        double at(double x, double z);
    }

    /**
     * Where another street or road ends and this one begins.
     *
     * @param point  index of the last point that belongs to the other
     * @param along  distance of that point along this road
     */
    private record Gate(int point, double along, Level level) {
    }

    private interface Gates {
        /** @param along  distance of each point along the road */
        Gate[] find(double[] along);
    }

    /** The road's own heights, adjusted to meet what is at both ends. */
    private record Profile(double[] y, double[] along, Kind[] kinds, Gate from, Gate to) {
    }

    /** Finds out what was built on a highway later. */
    interface Settling {
        List<Camp> camps(RoadBuilder road);
    }

    private interface Dressing {
        Roadside make(Roadside.Way way);
    }

    private final long seed;
    private final int sea;
    private final Planner planner;
    private final Road road;
    private final Gates gates;
    /** The highway this road joins, or null if it is one itself. */
    private final RoadBuilder joined;
    /** Half the width of the carriageway. */
    private final double half;
    /** See {@link Mood}. */
    private final int damage;
    private final Lines<Road> lines;
    private final Dressing dressing;
    private volatile Profile profile;
    private volatile Roadside roadside;
    /** Null where nobody ever comes back. */
    private final Settling settling;
    /** Finds the road from further away, since huts hang far out from it. */
    private final Lines<Road> wide = new Lines<>(CAMP);
    private volatile List<Camp> camps;

    private RoadBuilder(long seed, int sea, Planner planner, Road road, double half, RoadBuilder joined, int damage, Gates gates, Dressing dressing,
                        Settling settling) {
        this.seed = seed;
        this.sea = sea;
        this.planner = planner;
        this.road = road;
        this.half = half;
        this.joined = joined;
        this.damage = damage;
        this.gates = gates;
        this.dressing = dressing;
        this.settling = settling;
        this.lines = new Lines<>((int) Math.ceil(half + Roadside.WIDTH));
        List<Road.Point> points = road.points();
        double along = 0;
        for (int i = 1; i < points.size(); i++) {
            Lines.Segment<Road> segment = new Lines.Segment<>(road, i, points.get(i - 1).x(), points.get(i - 1).z(),
                    points.get(i).x(), points.get(i).z(), along);
            lines.add(segment);
            if (settling != null) {
                wide.add(segment);
            }
            along += segment.length();
        }
    }

    static RoadBuilder highway(long seed, int sea, Planner planner, Highway highway, int damage, Settling settling) {
        List<Road.Point> points = highway.road().points();
        Realm realm = planner.realm();
        return new RoadBuilder(seed, sea, planner, highway.road(), HIGHWAY, null, damage, along -> {
            int from = lastStreet(planner, highway.from(), points);
            int to = points.size() - 1 - lastStreet(planner, highway.to(), points.reversed());
            return new Gate[]{new Gate(from, along[from], streets(planner.plan(highway.from()), damage)),
                    new Gate(to, along[to], streets(planner.plan(highway.to()), damage))};
        }, realm == Realm.NETHER ? null : way -> {
            Map<Town, Double> exits = new LinkedHashMap<>();
            planner.townsOn(highway).forEach(town -> exits.put(town, along(points, town.access().point()) - along(points, lastStreet(planner, highway.from(), points))));
            return Roadside.highway(seed, planner, sea, highway, way, HIGHWAY, exits, damage);
        }, settling);
    }

    /** The road from a town's main street to the highway. */
    static RoadBuilder country(long seed, int sea, Planner planner, Town town, Road road, RoadBuilder highway, int damage) {
        int last = road.points().size() - 1;
        return new RoadBuilder(seed, sea, planner, road, COUNTRY, highway, damage, along -> new Gate[]{
                new Gate(0, 0, streets(planner.plan(town), damage)), new Gate(last, along[last], highway::levelAt)},
                way -> Roadside.country(seed, planner, sea, town, way, COUNTRY, damage), null);
    }

    private static double along(List<Road.Point> points, int point) {
        double along = 0;
        for (int i = 1; i <= point; i++) {
            along += Math.hypot(points.get(i).x() - points.get(i - 1).x(), points.get(i).z() - points.get(i - 1).z());
        }
        return along;
    }

    /** The open part of the road, between the streets at both ends. */
    private Roadside.Way way() {
        Profile profile = profile();
        List<Road.Point> points = road.points();
        double start = profile.from.along;
        double length = profile.to.along - start;
        return new Roadside.Way() {
            @Override
            public boolean isHeld(double along, boolean forward) {
                double at = start + (forward ? along : length - along);
                return isCamp(at) || isCamp(at - 5) || isCamp(at + 5);
            }

            @Override
            public double length() {
                return length;
            }

            @Override
            public Roadside.Spot at(double along, boolean forward) {
                double target = start + Math.max(0, Math.min(length, forward ? along : length - along));
                int i = 1;
                while (i < points.size() - 1 && profile.along[i] < target) {
                    i++;
                }
                Road.Point a = points.get(i - 1);
                Road.Point b = points.get(i);
                double whole = Math.max(1e-6, profile.along[i] - profile.along[i - 1]);
                double t = Math.max(0, Math.min(1, (target - profile.along[i - 1]) / whole));
                int sign = forward ? 1 : -1;
                return new Roadside.Spot(a.x() + (b.x() - a.x()) * t, a.z() + (b.z() - a.z()) * t, profile.y[i - 1] + (profile.y[i] - profile.y[i - 1]) * t,
                        (b.x() - a.x()) / whole * sign, (b.z() - a.z()) / whole * sign, profile.kinds[i - 1] == Kind.GROUND && profile.kinds[i] == Kind.GROUND);
            }
        };
    }

    /** Whatever people built here later. Comes last of all. */
    void settle(Canvas canvas) {
        if (settling != null && !wide.near(canvas.minX() + 8, canvas.minZ() + 8).isEmpty()) {
            camps().forEach(camp -> camp.build(canvas));
        }
    }

    List<Camp> camps() {
        List<Camp> known = camps;
        if (known == null) {
            known = settling == null ? List.of() : settling.camps(this);
            camps = known;
        }
        return known;
    }

    private boolean isCamp(double along) {
        for (Camp camp : camps()) {
            if (camp.covers(along)) {
                return true;
            }
        }
        return false;
    }

    /** Height of the surface at this distance from the start of the road, measured along it. */
    double heightAt(double along) {
        Profile profile = profile();
        int i = 1;
        while (i < profile.along.length - 1 && profile.along[i] < along) {
            i++;
        }
        double t = Math.clamp((along - profile.along[i - 1]) / Math.max(1e-6, profile.along[i] - profile.along[i - 1]), 0.0, 1.0);
        return profile.y[i - 1] + (profile.y[i] - profile.y[i - 1]) * t;
    }

    /** True if the road runs east and west there, more than north and south. */
    boolean isEastWest(double along) {
        Profile profile = profile();
        int i = 1;
        while (i < profile.along.length - 1 && profile.along[i] < along) {
            i++;
        }
        Road.Point a = road.points().get(i - 1);
        Road.Point b = road.points().get(i);
        return Math.abs(b.x() - a.x()) > Math.abs(b.z() - a.z());
    }

    /** Signs, poles and wrecks. They come after every road is built, since some stand on the shoulder. */
    void dress(Canvas canvas, List<Site> cities) {
        if (dressing == null || lines.near(canvas.minX() + 8, canvas.minZ() + 8).isEmpty()) {
            return;
        }
        Roadside known = roadside;
        if (known == null) {
            known = dressing.make(way());
            roadside = known;
        }
        known.build(canvas, cities);
    }

    private static int lastStreet(Planner planner, City city, List<Road.Point> outward) {
        return Math.max(0, planner.plan(city).pointsInside(outward) - 1);
    }

    private static Level streets(CityPlan plan, int damage) {
        return new Ground(plan, Ground.isSunk(plan.city().identity(), damage))::level;
    }

    /** Height of the surface at the closest point of the road. */
    private double levelAt(double x, double z) {
        Lines.Hit<Road> hit = lines.nearest(x, z);
        if (hit == null) {
            return planner.heightAt((int) x, (int) z);
        }
        double[] y = profile().y;
        int i = hit.segment().index();
        return y[i - 1] + (y[i] - y[i - 1]) * hit.t();
    }

    /** Distance from the middle of the road, or infinity if it is nowhere near. */
    private double distance(double x, double z) {
        Lines.Hit<Road> hit = lines.nearest(x, z);
        return hit == null ? Double.POSITIVE_INFINITY : Math.abs(hit.across());
    }

    /** Asks for the plans of whatever is at both ends, so this waits until the road is really being built. */
    private Profile profile() {
        Profile known = profile;
        if (known == null) {
            // Two threads may both work it out, and get the same result
            known = grade();
            profile = known;
        }
        return known;
    }

    private Profile grade() {
        List<Road.Point> points = road.points();
        int n = points.size();
        double[] along = new double[n];
        double[] y = new double[n];
        for (int i = 0; i < n; i++) {
            y[i] = points.get(i).y();
            along[i] = i == 0 ? 0 : along[i - 1] + Math.hypot(points.get(i).x() - points.get(i - 1).x(), points.get(i).z() - points.get(i - 1).z());
        }
        Gate[] ends = gates.find(along);
        double[] streets = Arrays.stream(ends).mapToDouble(gate -> gate.level.at(points.get(gate.point).x(), points.get(gate.point).z())).toArray();
        double grade = joined == null ? Road.MAX_GRADE : Math.max(COUNTRY_GRADE, Math.abs(streets[1] - streets[0]) / Math.max(1, along[n - 1]) * 1.05);
        for (int end = 0; end < 2; end++) {
            for (int i = 0; i < n; i++) {
                double most = Math.abs(along[i] - ends[end].along) * grade;
                y[i] = Math.max(streets[end] - most, Math.min(streets[end] + most, y[i]));
            }
        }
        Kind[] kinds = new Kind[n];
        for (int i = 0; i < n; i++) {
            double land = planner.heightAt(points.get(i).x(), points.get(i).z());
            kinds[i] = land < sea ? Kind.BRIDGE : y[i] - land > 7 ? Kind.VIADUCT : land - y[i] > 9 ? Kind.TUNNEL : Kind.GROUND;
        }
        return new Profile(y, along, kinds, ends[0], ends[1]);
    }

    double[] heights() {
        return profile().y;
    }

    int firstPoint() {
        return profile().from.point;
    }

    int lastPoint() {
        return profile().to.point;
    }

    void build(Canvas canvas, List<Site> cities) {
        if (lines.near(canvas.minX() + 8, canvas.minZ() + 8).isEmpty()) {
            return;
        }
        for (int x = canvas.minX(); x < canvas.minX() + 16; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                Lines.Hit<Road> hit = lines.nearest(x + 0.5, z + 0.5);
                if (hit != null && Math.abs(hit.across()) < half + SHOULDER) {
                    column(canvas, cities, x, z, hit);
                }
            }
        }
    }

    private void column(Canvas canvas, List<Site> cities, int x, int z, Lines.Hit<Road> hit) {
        Profile profile = profile();
        int i = hit.segment().index();
        if (i <= profile.from.point || i > profile.to.point) {
            return;
        }
        Kind kind = profile.kinds[hit.t() < 0.5 ? i - 1 : i];
        double level = profile.y[i - 1] + (profile.y[i] - profile.y[i - 1]) * hit.t();
        level += tilt(profile.from, x, z, hit) + tilt(profile.to, x, z, hit);
        int surface = canvas.surface(x, z);
        boolean overStreet = false;
        for (Site city : cities) {
            surface = city.landscaped(x, z, surface);
            LotMap lots = city.layout.lots();
            if (lots.lotAt(x, z) != null) {
                return;
            }
            if (lots.roadAt(x, z) != null || lots.isPavement(x, z)) {
                if (level < city.ground.level(x + 0.5, z + 0.5) + 7) {
                    return;
                }
                overStreet = true;
            }
        }
        double across = Math.abs(hit.across());
        boolean deck = across < half;
        if (joined != null) {
            double toHighway = joined.distance(x + 0.5, z + 0.5);
            if (toHighway < HIGHWAY || !deck && toHighway < HIGHWAY + SHOULDER) {
                if (deck || toHighway < 1) {
                    // Whoever turns off must get past the barriers
                    canvas.set(x, (int) Math.ceil(joined.levelAt(x + 0.5, z + 0.5)), z, AIR);
                }
                return;
            }
        }
        int halves = (int) Math.round(level * 2);
        boolean slab = Math.floorMod(halves, 2) == 1;
        int top = Math.floorDiv(halves, 2) - (slab ? 0 : 1);
        int along = (int) Math.floor(hit.along());

        if (canvas instanceof Underworld under && !under.isOpen(x, z)) {
            // No city made room here, so the road cuts through walls and leaps over caves as they come
            boolean buried = under.isBuried(x, top, z);
            kind = buried ? Kind.TUNNEL : Kind.VIADUCT;
            if (buried) {
                tunnel(canvas, x, z, top, across, along);
            } else if (deck) {
                bridge(canvas, x, z, top, across, along, top + 5);
            }
        } else if (overStreet) {
            if (!deck) {
                return;
            }
            canvas.set(x, top - 1, z, "smooth_stone");
        } else if (kind == Kind.TUNNEL && surface > top + 7) {
            tunnel(canvas, x, z, top, across, along);
        } else if (kind == Kind.BRIDGE || kind == Kind.VIADUCT || surface < Math.min(sea - 1, top - 5)) {
            if (!deck) {
                return;
            }
            bridge(canvas, x, z, top, across, along, surface);
        } else {
            // On the ground: level the road bed, and slope the land beside it
            int slope = deck ? 0 : (int) Math.round((across - half) * 1.3);
            int target = deck ? top + 1 : Math.max(top + 1 - slope, Math.min(top + 1 + slope, surface));
            if (!deck && surface < sea) {
                return;
            }
            String ground = canvas.topBlock(x, z);
            for (int y = target - 1; y > target - 30 && (y >= surface - 1 || !canvas.isSolid(x, y, z)); y--) {
                canvas.set(x, y, z, deck ? "stone" : y == target - 1 ? ground : "dirt");
            }
            // A little higher than the land, in case something already grows there
            for (int y = target; y < surface + (deck ? 3 : 0); y++) {
                canvas.set(x, y, z, AIR);
            }
            if (!deck) {
                return;
            }
        }
        if (deck) {
            String surfaceBlock = surface(x, z, across, along);
            canvas.set(x, slab ? top - 1 : top, z, surfaceBlock);
            if (slab) {
                canvas.set(x, top, z, surfaceBlock.equals("grass_block") || surfaceBlock.equals("gravel") || surfaceBlock.equals("coarse_dirt") ? AIR
                        : (surfaceBlock.endsWith("_concrete") ? surfaceBlock : "gray_concrete") + "_slab");
            }
            if ((across > half - 1 || across < 0.6) && isCamp(hit.along())) {
                return;
            }
            if (across > half - 1 && (kind != Kind.GROUND || overStreet || surface < top - 5)) {
                canvas.set(x, top + 1, z, "stone_brick_wall");
            } else if (joined == null && across < 0.6 && roll(x, 3, z) > Mood.at(damage, -1, 0.05, 0.1, 0.15, 0.35, 0.6, 0.85)) {
                canvas.set(x, top + 1, z, "stone_brick_wall");
            }
        }
    }

    /** Close to a street that slopes sideways, the highway does too, so that they meet without a step. */
    private static double tilt(Gate gate, int x, int z, Lines.Hit<Road> hit) {
        double weight = 1 - Math.abs(hit.along() - gate.along) / UNTILT;
        if (weight <= 0) {
            return 0;
        }
        Lines.Segment<Road> s = hit.segment();
        double middle = gate.level.at(s.x1() + (s.x2() - s.x1()) * hit.t(), s.z1() + (s.z2() - s.z1()) * hit.t());
        return (gate.level.at(x + 0.5, z + 0.5) - middle) * weight;
    }

    private String surface(int x, int z, double across, int along) {
        double roll = roll(x, 1, z);
        double patch = Rand.roll(seed, Math.floorDiv(x, 4), 2, Math.floorDiv(z, 4));
        double faded = Mood.at(damage, -1, 0.3, 0.7, 1, 1.6, 2.2, 3);
        // Nobody has looked after the small roads for even longer
        if (patch < (joined == null ? 0.06 : 0.16) * Mood.at(damage, 0, 0.3, 0.6, 1, 2, 3, 4.5) && roll < 0.7) {
            return roll < 0.35 ? "gravel" : "grass_block";
        }
        if (joined != null) {
            boolean edge = across > half - 1;
            boolean line = across < 0.6 && Math.floorMod(along, 8) < 4 && roll > 0.3 * faded;
            return edge ? roll < 0.5 ? "gravel" : roll < 0.7 ? "coarse_dirt" : "gray_concrete" : line ? "yellow_concrete"
                    : damage == Mood.WHOLE || roll > 0.14 ? "gray_concrete" : roll < 0.08 ? "gray_concrete_powder" : "tuff";
        }
        if (Math.abs(across - 3.2) < 0.5 && Math.floorMod(along, 10) < 5 && roll > 0.15 * faded) {
            return "white_concrete";
        }
        return across > half - 1 ? "light_gray_concrete" : damage == Mood.WHOLE ? "gray_concrete" : roll < 0.12 ? "gray_concrete_powder" : roll < 0.16 ? "tuff" : "gray_concrete";
    }

    private void bridge(Canvas canvas, int x, int z, int top, double across, int along, int surface) {
        canvas.set(x, top - 1, z, "smooth_stone");
        canvas.set(x, top - 2, z, across > half - 2.5 || across < 1 ? "stone_bricks" : AIR);
        int toPier = Math.floorMod(along, PIER_SPACING);
        if (toPier < 3) {
            boolean head = across < half - 1;
            boolean leg = across > half * 0.3 && across < half * 0.8;
            for (int y = top - 2; head && y >= top - 3; y--) {
                canvas.set(x, y, z, "stone_bricks");
            }
            for (int y = top - 4; leg && y > top - 120 && (y >= surface - 1 || !canvas.isSolid(x, y, z)); y--) {
                canvas.set(x, y, z, bricks(x, y, z, 0.12));
            }
        }
        for (int y = top + 1; y < Math.max(surface, top + 5); y++) {
            canvas.set(x, y, z, AIR);
        }
    }

    private void tunnel(Canvas canvas, int x, int z, int top, double across, int along) {
        if (across > half + 1) {
            return;
        }
        boolean wall = across >= half;
        int height = across > half - 1.5 ? 5 : 6;
        canvas.set(x, top - 1, z, "stone_bricks");
        for (int y = top; y <= top + height + 1; y++) {
            boolean shell = wall || y == top + height + 1 || y > top + height;
            canvas.set(x, y, z, shell ? bricks(x, y, z, 0.2) : AIR);
        }
        if (!wall && Math.floorMod(along, 16) < 2 && across > half * 0.3 && across < half * 0.62) {
            canvas.set(x, top + height + 1, z, roll(along / 16, 5, 0) < Mood.at(damage, 2, 0.6, 0.35, 0.15, 0.08, 0.04, 0.02) ? "sea_lantern" : "light_gray_concrete");
        }
    }

    private String bricks(int x, int y, int z, double cracked) {
        return roll(x, y, z) < cracked * Mood.at(damage, 0, 0.3, 0.6, 1, 1.5, 2, 2.5) ? "cracked_stone_bricks" : "stone_bricks";
    }

    private double roll(int x, int y, int z) {
        return Rand.roll(seed, x, y, z);
    }
}
