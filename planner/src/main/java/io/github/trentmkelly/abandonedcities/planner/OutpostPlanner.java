package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.Outpost.Holder;

import java.util.ArrayList;
import java.util.List;

/** Decides which outposts there are on one highway. Most have none. */
final class OutpostPlanner {

    /** How likely a long bridge is held by either side, if both kinds are allowed. */
    private static final double VILLAGERS = 0.42;
    private static final double PILLAGERS = 0.26;
    private static final double ROADBLOCKS = 0.4;
    /** Some wrecks are only wrecks, and behind some there is only somebody else who is stuck. */
    private static final double AMBUSHES = 0.55;
    private static final double STUCK = 0.2;
    private static final int SHORTEST_BRIDGE = 60;
    private static final int LONGEST_VILLAGE = 116;
    /** How far everything stays away from cities and towns, in blocks. */
    private static final int LONELY = 260;
    private static final int OFF_TOWN = 50;
    private static final int ROADBLOCK = 9;
    private static final int TRIES = 24;

    private final long seed;
    private final Terrain terrain;
    private final WorldOptions options;
    private final Highway highway;
    private final List<Road.Point> points;
    private final List<Town> towns;
    private final double[] along;
    private final Rand rand;
    private final List<Outpost> found = new ArrayList<>();

    /** @param towns  all that are anywhere near the highway */
    OutpostPlanner(long seed, Terrain terrain, WorldOptions options, Highway highway, List<Town> towns) {
        this.seed = seed;
        this.terrain = terrain;
        this.options = options;
        this.highway = highway;
        this.points = highway.road().points();
        this.towns = towns;
        this.along = new double[points.size()];
        for (int i = 1; i < along.length; i++) {
            along[i] = along[i - 1] + Road.distance(points.get(i - 1), points.get(i));
        }
        this.rand = Rand.at(seed, "outposts", highway.from().x() + highway.to().x(), highway.from().z() + highway.to().z());
    }

    List<Outpost> plan() {
        bridges();
        roadblock();
        return List.copyOf(found);
    }

    private void bridges() {
        for (int first = 1; first < points.size(); first++) {
            if (!isRaised(first)) {
                continue;
            }
            int last = first;
            while (last + 1 < points.size() && isRaised(last + 1)) {
                last++;
            }
            double length = along[last] - along[first];
            double roll = rand.nextDouble();
            double shift = rand.nextDouble();
            boolean friendly = roll < VILLAGERS;
            boolean held = friendly ? options.villagerOutposts() : roll < VILLAGERS + PILLAGERS && options.pillagerOutposts();
            if (held && length >= SHORTEST_BRIDGE) {
                double used = Math.min(LONGEST_VILLAGE, length - 6);
                double from = along[first] + 3 + shift * (length - 6 - used);
                add(Outpost.Kind.BRIDGE, friendly ? Holder.VILLAGERS : Holder.PILLAGERS, from, from + used);
            }
            first = last;
        }
    }

    private boolean isRaised(int point) {
        Road.Kind kind = points.get(point).kind();
        return kind == Road.Kind.BRIDGE || kind == Road.Kind.VIADUCT;
    }

    /** On open, level ground, where nobody expects it. */
    private void roadblock() {
        boolean blocked = rand.chance(ROADBLOCKS);
        double roll = rand.nextDouble();
        Holder holder = roll < AMBUSHES ? options.pillagerOutposts() ? Holder.PILLAGERS : Holder.NOBODY
                : roll < AMBUSHES + STUCK && options.villagerOutposts() ? Holder.VILLAGERS : Holder.NOBODY;
        for (int i = 0; i < TRIES && blocked && (options.villagerOutposts() || options.pillagerOutposts()); i++) {
            int point = 3 + rand.nextInt(Math.max(1, points.size() - 6));
            if (isLevel(point) && add(Outpost.Kind.ROADBLOCK, holder, along[point] - ROADBLOCK, along[point] + ROADBLOCK)) {
                return;
            }
        }
    }

    private boolean isLevel(int point) {
        if (point < 2 || point > points.size() - 3) {
            return false;
        }
        Road.Point middle = points.get(point);
        for (int i = point - 2; i <= point + 2; i++) {
            Road.Point near = points.get(i);
            if (near.kind() != Road.Kind.GROUND || Math.abs(near.y() - middle.y()) > 0.02 * Math.max(8, Math.abs(along[i] - along[point]))
                    || terrain.height(near.x(), near.z()) < terrain.seaLevel() + 1) {
                return false;
            }
        }
        for (int[] side : new int[][]{{9, 0}, {-9, 0}, {0, 9}, {0, -9}}) {
            if (Math.abs(terrain.height(middle.x() + side[0], middle.z() + side[1]) - middle.y()) > 3) {
                return false;
            }
        }
        return true;
    }

    /** Unless something else is too close. */
    private boolean add(Outpost.Kind kind, Holder holder, double from, double to) {
        double middle = (from + to) / 2;
        int i = 1;
        while (i < points.size() - 1 && along[i] < middle) {
            i++;
        }
        Road.Point a = points.get(i - 1);
        Road.Point b = points.get(i);
        double t = (middle - along[i - 1]) / Math.max(1e-6, along[i] - along[i - 1]);
        int x = (int) Math.round(a.x() + (b.x() - a.x()) * t);
        int z = (int) Math.round(a.z() + (b.z() - a.z()) * t);
        double half = (to - from) / 2;
        for (City city : List.of(highway.from(), highway.to())) {
            if (Math.hypot((double) city.x() - x, (double) city.z() - z) < city.radius() * CityPlan.REACH_PERCENT / 100.0 + half + LONELY) {
                return false;
            }
        }
        for (Town town : towns) {
            Road.Point join = town.access().highway() == null ? null : town.access().highway().road().points().get(town.access().point());
            if (Math.hypot((double) town.x() - x, (double) town.z() - z) < town.reach() + half + OFF_TOWN
                    || join != null && Math.hypot((double) join.x() - x, (double) join.z() - z) < half + OFF_TOWN * 2) {
                return false;
            }
        }
        if (found.stream().anyMatch(other -> from < other.to() + LONELY && other.from() < to + LONELY)) {
            return false;
        }
        found.add(new Outpost(kind, holder, highway, from, to, x, z, Rand.hash(seed ^ 0x6f7574L, x, z)));
        return true;
    }
}
