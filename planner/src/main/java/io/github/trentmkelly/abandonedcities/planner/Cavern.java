package io.github.trentmkelly.abandonedcities.planner;

import java.util.Arrays;

/**
 * The hollow a Nether city stands in: high above its middle, lower over the outskirts, and closing a little way beyond
 * the last houses.
 */
public final class Cavern {

    /** Rock from here on belongs to the roof of the Nether, and nothing may dig into it. */
    public static final int HIGHEST = 119;
    /** Between the highest block of a building and the rock above it. */
    private static final int CLEARANCE = 4;
    private static final int CELL = CityPlan.CELL;
    /** Cells looked at beyond the plan on each side. */
    private static final int BORDER = 5;
    /** Width of the strip around the city in which the cavern closes. Together with the wobble it stays within 56 blocks. */
    private static final int RIM = 40;
    private static final int WOBBLE = 10;
    /** Height of the roof over the outskirts, and the most it gains towards the middle. */
    private static final int LOW = 84;
    private static final int RISE = 32;
    /** How far around a landmark the roof is raised for it. */
    private static final double DOME = 44;

    private final CityPlan plan;
    private final int size;
    /** In blocks: how far outside of the city, and how far from its edge on the inside. */
    private final double[] outside;
    private final double[] inside;
    private final Noise edge;
    private final Noise bumps;

    Cavern(long seed, CityPlan plan) {
        this.plan = plan;
        this.size = plan.width() / CELL + BORDER * 2;
        this.outside = new double[size * size];
        this.inside = new double[size * size];
        for (int i = 0; i < outside.length; i++) {
            boolean city = plan.contains(minX() + (i % size + 0.5) * CELL, minZ() + (i / size + 0.5) * CELL);
            outside[i] = city ? 0 : 999;
            inside[i] = city ? 999 : 0;
        }
        for (double[] field : Arrays.asList(outside, inside)) {
            spread(field, 1);
            spread(field, -1);
        }
        Rand rand = Rand.at(seed, "cavern", plan.city().cellX(), plan.city().cellZ());
        this.edge = new Noise(rand.nextLong());
        this.bumps = new Noise(rand.nextLong());
    }

    private int minX() {
        return plan.minX() - BORDER * CELL;
    }

    private int minZ() {
        return plan.minZ() - BORDER * CELL;
    }

    /** 1 throughout the city and around its landmarks, then falling to 0 where the rock was never touched. */
    public double openness(double x, double z) {
        double past = sample(outside, x, z) - CELL * 0.4;
        for (CityPlan.Landmark landmark : plan.landmarks()) {
            // A plot at the edge reaches further than the city itself
            past = Math.min(past, away(landmark, x, z));
        }
        if (past <= 0) {
            return 1;
        }
        return NetherTerrain.clamp(1 - (past - 6 + edge.fractal(x / 34, z / 34, 2) * WOBBLE) / RIM);
    }

    /**
     * The first layer of rock above.
     *
     * @param floor  height of the ground here, which the roof comes down to at the rim
     */
    public int roofAt(double x, double z, double floor) {
        double open = openness(x, z);
        double roof = LOW + Math.min(RISE, sample(inside, x, z) * 0.2) + bumps.fractal(x / 46, z / 46, 3) * 9;
        for (CityPlan.Landmark landmark : plan.landmarks()) {
            double away = away(landmark, x, z);
            if (away < DOME) {
                roof = Math.max(roof, HIGHEST - NetherTerrain.smooth(0, DOME, away) * (HIGHEST - LOW));
            }
        }
        double arch = Math.sqrt(1 - (1 - open) * (1 - open));
        return (int) Math.round(floor + (Math.min(HIGHEST, roof) - floor) * arch);
    }

    /** Distance to a landmark's plot and the strip around it. */
    private static double away(CityPlan.Landmark landmark, double x, double z) {
        double half = landmark.type().size() / 2.0 + 6;
        return Math.hypot(Math.max(0, Math.abs(x - landmark.x()) - half), Math.max(0, Math.abs(z - landmark.z()) - half));
    }

    /** The highest layer that a building may reach here. */
    int headroom(int minX, int minZ, int maxX, int maxZ) {
        int least = HIGHEST;
        for (int x : new int[]{minX, (minX + maxX) / 2, maxX}) {
            for (int z : new int[]{minZ, (minZ + maxZ) / 2, maxZ}) {
                least = Math.min(least, roofAt(x, z, plan.heightAt(x, z)));
            }
        }
        return least - CLEARANCE;
    }

    /** One sweep of a distance transform. Two in opposite directions reach every cell. */
    private void spread(double[] field, int step) {
        for (int i = step > 0 ? 0 : field.length - 1; i >= 0 && i < field.length; i += step) {
            int cx = i % size;
            int cz = i / size;
            for (int[] from : new int[][]{{-step, 0}, {-step, -step}, {0, -step}, {step, -step}}) {
                int nx = cx + from[0];
                int nz = cz + from[1];
                if (nx >= 0 && nz >= 0 && nx < size && nz < size) {
                    double length = from[0] == 0 || from[1] == 0 ? CELL : CELL * 1.41;
                    field[i] = Math.min(field[i], field[nx + nz * size] + length);
                }
            }
        }
    }

    private double sample(double[] field, double x, double z) {
        double gx = (x - minX()) / CELL - 0.5;
        double gz = (z - minZ()) / CELL - 0.5;
        double cx = Math.max(0, Math.min(size - 1.001, gx));
        double cz = Math.max(0, Math.min(size - 1.001, gz));
        int ix = (int) cx;
        int iz = (int) cz;
        double tx = cx - ix;
        double tz = cz - iz;
        int i = ix + iz * size;
        double value = (field[i] * (1 - tx) + field[i + 1] * tx) * (1 - tz) + (field[i + size] * (1 - tx) + field[i + size + 1] * tx) * tz;
        // Beyond the grid the distance keeps growing
        return field == outside ? value + (Math.abs(gx - cx) + Math.abs(gz - cz)) * CELL : value;
    }
}
