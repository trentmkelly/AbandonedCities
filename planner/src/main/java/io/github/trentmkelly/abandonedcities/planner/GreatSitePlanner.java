package io.github.trentmkelly.abandonedcities.planner;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;

/** Looks for land on which something enormous could have been built, where nobody else built anything. */
final class GreatSitePlanner {

    /** Chance that there is anything in a cell at all. */
    private static final double CHANCE = 0.9;
    /** So many of the best places get a closer look. */
    private static final int FINALISTS = 9;
    private static final int FAR_STEP = 64;
    private static final double NEVER = 1000;
    /** Samples on each side of the middle. */
    private static final int STEPS = 5;
    /** How far most of the land may be above or below the rest, in blocks. */
    private static final double UNEVEN = 23;
    /** Share of the land that may be under water. */
    private static final double PONDS = 0.2;
    private static final double DEPTH = 17;
    /** Height of a mountain from its foot to where something can be built near its top. */
    private static final int LEAST_RISE = 30;
    private static final int MOST_RISE = 110;
    /** How many blocks the land and the sea bed of a shore may be too high or too low, on average. */
    private static final double ROUGH_SHORE = 2.5;
    /** Colder seas are full of icebergs. */
    private static final double COLDEST = 0.24;
    /** Blocks between it and whatever else was built. */
    private static final int APART = 40;

    /** @param turns  which way it has to face, or -1 if that does not matter */
    private record Spot(int x, int z, int floor, double flaws, int turns, int rise) {
    }

    private final long seed;
    private final Terrain terrain;
    private final Planner planner;
    private final Catalog catalog;
    private final int spacing;

    GreatSitePlanner(long seed, Terrain terrain, Planner planner, Catalog catalog, int spacing) {
        this.seed = seed;
        this.terrain = terrain;
        this.planner = planner;
        this.catalog = catalog;
        this.spacing = spacing;
    }

    /** Null if nothing fits into this cell. */
    GreatSite find(int cellX, int cellZ) {
        Rand rand = Rand.at(seed, "great site", cellX, cellZ);
        if (!rand.chance(CHANCE)) {
            return null;
        }
        Overview land = new Overview(cellX * spacing, cellZ * spacing);
        for (GreatSite.Kind kind : order(rand)) {
            for (int[] place : land.best(kind, rand)) {
                Spot spot = look(kind, place[0], place[1]);
                if (spot != null && isFree(spot, kind)) {
                    return settle(rand, spot, kind);
                }
            }
        }
        return null;
    }

    /** The heights of a whole cell, far apart, to find out where a closer look is worth it. */
    private final class Overview {

        private final int minX;
        private final int minZ;
        private final int count = spacing / FAR_STEP + 1;
        private final double[] above = new double[count * count];

        Overview(int minX, int minZ) {
            this.minX = minX;
            this.minZ = minZ;
            for (int i = 0; i < above.length; i++) {
                above[i] = terrain.height(minX + i % count * FAR_STEP, minZ + i / count * FAR_STEP) - terrain.seaLevel();
            }
        }

        /** The most promising places, best first. */
        List<int[]> best(GreatSite.Kind kind, Rand rand) {
            // Two sites never touch, even if both are at the edge of their cells
            int edge = Math.min(count / 2, Math.ceilDiv(kind.radius + GreatSite.SLOPE + 10, FAR_STEP));
            int around = Math.max(1, Math.round((float) kind.radius / FAR_STEP));
            List<double[]> found = new ArrayList<>();
            for (int i = edge; i < count - edge; i++) {
                for (int k = edge; k < count - edge; k++) {
                    double flaws = flaws(kind, i, k, around);
                    if (flaws < UNEVEN * 1.7) {
                        found.add(new double[]{minX + i * FAR_STEP, minZ + k * FAR_STEP, flaws + rand.nextDouble() * 4});
                    }
                }
            }
            found.sort(Comparator.comparingDouble(place -> place[2]));
            List<int[]> best = new ArrayList<>();
            for (double[] place : found) {
                // Places next to each other tend to have the same neighbours
                if (best.size() < FINALISTS && best.stream().noneMatch(other -> Math.max(Math.abs(other[0] - place[0]), Math.abs(other[1] - place[1])) < FAR_STEP * 3)) {
                    best.add(new int[]{(int) place[0], (int) place[1]});
                }
            }
            return best;
        }

        private double flaws(GreatSite.Kind kind, int i, int k, int around) {
            double least = Double.MAX_VALUE;
            double most = -Double.MAX_VALUE;
            for (int dx = -around; dx <= around; dx++) {
                for (int dz = -around; dz <= around; dz++) {
                    double height = above[i + dx + (k + dz) * count];
                    least = Math.min(least, height);
                    most = Math.max(most, height);
                }
            }
            return switch (kind.land) {
                case LEVEL -> above[i + k * count] < 0 ? NEVER : (most - Math.max(least, -4)) * 0.6;
                case SHORE -> Math.abs(above[i + k * count]) > 7 || least > -4 || most < 1 ? NEVER : Math.max(0, most - 12) + Math.max(0, -least - 25);
                case MOUNTAIN -> least < 1 || most - least < LEAST_RISE ? NEVER : Math.max(0, 60 - most + least) * 0.3;
                case DEEP_SEA -> most > -DEPTH ? NEVER : 0;
            };
        }
    }

    /** All kinds, in an order in which those with more weight tend to come first. */
    private static List<GreatSite.Kind> order(Rand rand) {
        GreatSite.Kind[] kinds = GreatSite.Kind.values();
        double[] keys = new double[kinds.length];
        for (int i = 0; i < keys.length; i++) {
            keys[i] = -Math.log(1 - rand.nextDouble()) / kinds[i].weight;
        }
        return Arrays.stream(kinds).sorted(Comparator.comparingDouble(kind -> keys[kind.ordinal()])).toList();
    }

    /** Null if it cannot be here. */
    private Spot look(GreatSite.Kind kind, int x, int z) {
        if (kind.land == GreatSite.Land.SHORE) {
            return lookForShore(kind, x, z);
        }
        if (kind.land == GreatSite.Land.MOUNTAIN) {
            return lookForMountain(kind, x, z);
        }
        double[] heights = new double[(STEPS * 2 + 1) * (STEPS * 2 + 1)];
        boolean deep = kind.land == GreatSite.Land.DEEP_SEA;
        int count = 0;
        int wet = 0;
        for (int dx = -STEPS; dx <= STEPS; dx++) {
            for (int dz = -STEPS; dz <= STEPS; dz++) {
                double height = terrain.height(x + dx * kind.radius / STEPS, z + dz * kind.radius / STEPS);
                if (deep && terrain.seaLevel() - height < DEPTH) {
                    return null;
                }
                wet += height < terrain.seaLevel() + 1 ? 1 : 0;
                if (!deep && wet > heights.length * PONDS) {
                    return null;
                }
                heights[count++] = height;
            }
        }
        if (deep) {
            return terrain.temperature(x, z) < COLDEST ? null : new Spot(x, z, terrain.seaLevel(), Rand.roll(seed, x, 0, z), -1, 0);
        }
        Arrays.sort(heights);
        double middle = heights[count / 2];
        double flaws = Math.max(heights[count * 19 / 20] - middle, middle - heights[count / 20]);
        return flaws > UNEVEN ? null : new Spot(x, z, (int) Math.max(Math.round(middle), terrain.seaLevel() + 3), flaws, -1, 0);
    }

    /** The front is on dry land, and the back in water that is not too deep. */
    private Spot lookForShore(GreatSite.Kind kind, int x, int z) {
        double middle = terrain.height(x, z) - terrain.seaLevel();
        if (Math.abs(middle) > 7) {
            return null;
        }
        Spot best = null;
        for (int turns = 0; turns < 4; turns++) {
            double flaws = 0;
            for (int along = -STEPS; along <= STEPS; along++) {
                for (int aside = -2; aside <= 2; aside++) {
                    int dx = aside * kind.radius / 3;
                    int dz = along * kind.radius / STEPS;
                    int atX = x + (turns == 0 ? dx : turns == 1 ? -dz : turns == 2 ? -dx : dz);
                    int atZ = z + (turns == 0 ? dz : turns == 1 ? dx : turns == 2 ? -dz : -dx);
                    double above = terrain.height(atX, atZ) - terrain.seaLevel();
                    // Steep cliffs and deep water are as bad as land and sea on the wrong side
                    flaws += along < -1 ? Math.max(0, above + 2) + Math.max(0, -above - 22) : along > 1 ? Math.max(0, -above) + Math.max(0, above - 12) : 0;
                }
            }
            flaws /= (STEPS * 2 + 1) * 5;
            if (flaws < ROUGH_SHORE && (best == null || flaws < best.flaws)) {
                best = new Spot(x, z, terrain.seaLevel() + 1, flaws, turns, 0);
            }
        }
        return best;
    }

    /** The front is high up, and from there the land falls all the way to the back. */
    private Spot lookForMountain(GreatSite.Kind kind, int x, int z) {
        Spot best = null;
        for (int turns = 0; turns < 4; turns++) {
            double[] rows = new double[STEPS * 2 + 1];
            double uneven = 0;
            for (int along = -STEPS; along <= STEPS; along++) {
                double[] row = new double[5];
                for (int aside = -2; aside <= 2; aside++) {
                    int dx = aside * kind.radius / 3;
                    int dz = along * kind.radius / STEPS;
                    int atX = x + (turns == 0 ? dx : turns == 1 ? -dz : turns == 2 ? -dx : dz);
                    int atZ = z + (turns == 0 ? dz : turns == 1 ? dx : turns == 2 ? -dz : -dx);
                    row[aside + 2] = terrain.height(atX, atZ);
                    rows[along + STEPS] += row[aside + 2] / row.length;
                }
                for (double height : row) {
                    uneven += Math.abs(height - rows[along + STEPS]) / (rows.length * row.length);
                }
            }
            double low = (rows[1] + rows[2]) / 2;
            double high = (rows[STEPS * 2 - 1] + rows[STEPS * 2 - 2]) / 2;
            double rise = high - low;
            if (low < terrain.seaLevel() + 3 || rise < LEAST_RISE || rise > MOST_RISE || uneven > UNEVEN * 0.7) {
                continue;
            }
            double flaws = uneven - rise * 0.1;
            if (best == null || flaws < best.flaws) {
                best = new Spot(x, z, (int) Math.round(low), flaws, turns, (int) Math.round(rise));
            }
        }
        return best;
    }

    private boolean isFree(Spot spot, GreatSite.Kind kind) {
        int reach = kind.radius + APART;
        int minX = spot.x - reach;
        int minZ = spot.z - reach;
        int maxX = spot.x + reach;
        int maxZ = spot.z + reach;
        if (!planner.sunkenTouching(minX, minZ, maxX, maxZ).isEmpty() || !planner.hiddenTouching(minX, minZ, maxX, maxZ).isEmpty()
                || !planner.citiesTouching(minX, minZ, maxX, maxZ).isEmpty()) {
            return false;
        }
        for (Town town : planner.townsTouching(minX, minZ, maxX, maxZ)) {
            if (Math.max(Math.abs(town.x() - spot.x), Math.abs(town.z() - spot.z)) < town.reach() + reach) {
                return false;
            }
        }
        return !planner.isRoadWithin(spot.x, spot.z, (int) (reach * 1.3));
    }

    private GreatSite settle(Rand rand, Spot spot, GreatSite.Kind kind) {
        City host = null;
        int reach = planner.citySpacing() * 2;
        for (City city : planner.citiesIn(spot.x - reach, spot.z - reach, spot.x + reach, spot.z + reach)) {
            if (host == null || distance(city, spot) < distance(host, spot)) {
                host = city;
            }
        }
        // Power leaves it on the other side
        int back = kind == GreatSite.Kind.POWER_STATION ? 2 : 0;
        int turns = spot.turns >= 0 ? spot.turns : host == null ? rand.nextInt(4) : (towards(host.x() - spot.x, host.z() - spot.z) + back) % 4;
        Identity identity = host != null ? host.identity() : Identity.choose(rand, catalog, SiteSurvey.of(terrain, spot.x, spot.z));
        return new GreatSite(kind, spot.x, spot.z, turns, spot.floor, spot.rise, identity, List.of(), rand.nextLong());
    }

    /** The quarter turns after which the front, which was drawn in the south, looks this way. */
    private static int towards(int dx, int dz) {
        return Math.abs(dx) > Math.abs(dz) ? dx < 0 ? 1 : 3 : dz > 0 ? 0 : 2;
    }

    private static double distance(City city, Spot spot) {
        return Math.hypot((double) city.x() - spot.x, (double) city.z() - spot.z);
    }
}
