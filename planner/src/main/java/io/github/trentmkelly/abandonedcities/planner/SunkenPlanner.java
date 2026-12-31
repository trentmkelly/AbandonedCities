package io.github.trentmkelly.abandonedcities.planner;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** Looks for the loneliest place in the deep sea. */
final class SunkenPlanner {

    /** Distance between the places looked at first, in blocks. */
    private static final int STEP = 256;
    /** How far to look for land, in steps. Further away makes no difference. */
    private static final int FAR = 7;
    /** No land may be closer to the middle of the city than this. */
    private static final int LONELY = 640;
    private static final int TRIES = 12;
    /** Depth of the sea bed below the surface: at the middle, and anywhere above the city. */
    private static final int DEEP = 21;
    private static final int WET = 11;
    /** Less water than this counts as land, because there will be an island somewhere near. */
    private static final int SHALLOW = 5;
    /** Colder seas are full of icebergs. */
    private static final double COLDEST = 0.24;

    private record Spot(int x, int z, double fromLand) {
    }

    private final long seed;
    private final Terrain terrain;
    private final int spacing;

    SunkenPlanner(long seed, Terrain terrain, int spacing) {
        this.seed = seed;
        this.terrain = terrain;
        this.spacing = spacing;
    }

    /** Null if no part of this cell is far enough from land. */
    SunkenCity find(int cellX, int cellZ) {
        int count = Math.ceilDiv(spacing, STEP);
        int size = count + FAR * 2;
        double[] depth = new double[size * size];
        for (int i = 0; i < depth.length; i++) {
            depth[i] = depth(cellX * spacing + (i % size - FAR) * STEP, cellZ * spacing + (i / size - FAR) * STEP);
        }
        List<Spot> spots = new ArrayList<>();
        for (int i = FAR; i < FAR + count; i++) {
            for (int k = FAR; k < FAR + count; k++) {
                if (depth[i + k * size] >= DEEP) {
                    double distance = fromLand(depth, size, i, k) * STEP;
                    if (distance >= LONELY) {
                        spots.add(new Spot(cellX * spacing + (i - FAR) * STEP, cellZ * spacing + (k - FAR) * STEP, distance));
                    }
                }
            }
        }
        spots.sort(Comparator.comparingDouble(Spot::fromLand).reversed().thenComparingInt(Spot::x).thenComparingInt(Spot::z));
        for (Spot spot : spots.subList(0, Math.min(TRIES, spots.size()))) {
            if (suits(spot)) {
                return new SunkenCity(spot.x, spot.z, Rand.at(seed, "sunken", spot.x, spot.z).nextLong());
            }
        }
        return null;
    }

    private double depth(int x, int z) {
        return terrain.seaLevel() - terrain.height(x, z);
    }

    /** Distance to the closest land, in steps. */
    private static double fromLand(double[] depth, int size, int x, int z) {
        double least = FAR;
        for (int dx = -FAR; dx <= FAR; dx++) {
            for (int dz = -FAR; dz <= FAR; dz++) {
                if (depth[x + dx + (z + dz) * size] < SHALLOW) {
                    least = Math.min(least, Math.hypot(dx, dz));
                }
            }
        }
        return least;
    }

    /** A closer look, for small islands and ridges between the places that were looked at. */
    private boolean suits(Spot spot) {
        if (terrain.temperature(spot.x, spot.z) < COLDEST) {
            return false;
        }
        for (int dx = -LONELY; dx <= LONELY; dx += 64) {
            for (int dz = -LONELY; dz <= LONELY; dz += 64) {
                double distance = Math.hypot(dx, dz);
                if (distance <= LONELY && depth(spot.x + dx, spot.z + dz) < (distance <= SunkenCity.REACH + 32 ? WET : SHALLOW)) {
                    return false;
                }
            }
        }
        return true;
    }
}
