package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.planner.Terrain;

/**
 * The land as the planner sees it, without generating any chunks. Vanilla shapes terrain around the height where its
 * depth function crosses zero, so solving for that gives a smooth estimate for the price of two samples.
 */
public final class NoiseTerrain implements Terrain {

    /** One of the functions that the game makes its land from. Safe to call from several threads. */
    @FunctionalInterface
    public interface Sampler {

        float at(int x, int y, int z);
    }

    private static final int STEP = 64;
    /** Measured on vanilla: the ground ends up this much above the estimate, give or take two blocks. */
    private static final double BIAS = 3;

    /** Where vanilla's biome bands begin, and the same points on the planner's scale from 0 to 1. */
    private static final double[] HEAT = {-1, -0.45, -0.15, 0.2, 0.55, 1};
    private static final double[] HEAT_SCALE = {0, 0.22, 0.4, 0.58, 0.74, 1};

    private final Sampler depth;
    private final Sampler temperature;
    private final Sampler vegetation;
    private final int seaLevel;

    public NoiseTerrain(Sampler depth, Sampler temperature, Sampler vegetation, int seaLevel) {
        this.depth = depth;
        this.temperature = temperature;
        this.vegetation = vegetation;
        this.seaLevel = seaLevel;
    }

    /** False for generators that have no usable depth function, such as floating islands. */
    boolean isUsable() {
        float low = depth.at(0, 0, 0);
        return low - depth.at(0, STEP, 0) > 0.01;
    }

    @Override
    public double height(int x, int z) {
        double low = depth.at(x, 0, z);
        double slope = (low - depth.at(x, STEP, z)) / STEP;
        return Math.max(-40, Math.min(300, low / slope + BIAS));
    }

    @Override
    public double temperature(int x, int z) {
        double heat = temperature.at(x, seaLevel, z);
        for (int i = 1; i < HEAT.length; i++) {
            if (heat < HEAT[i]) {
                double t = Math.max(0, (heat - HEAT[i - 1]) / (HEAT[i] - HEAT[i - 1]));
                return HEAT_SCALE[i - 1] + t * (HEAT_SCALE[i] - HEAT_SCALE[i - 1]);
            }
        }
        return 1;
    }

    @Override
    public double moisture(int x, int z) {
        double wet = Math.max(0, Math.min(1, 0.5 + vegetation.at(x, seaLevel, z) * 0.6));
        // Vanilla's hottest band is desert however humid it is
        return temperature.at(x, seaLevel, z) > 0.55 ? Math.min(wet, 0.3) : wet;
    }

    @Override
    public int seaLevel() {
        return seaLevel;
    }
}
