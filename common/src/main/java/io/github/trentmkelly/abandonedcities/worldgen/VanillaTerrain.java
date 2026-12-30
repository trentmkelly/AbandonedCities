package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.planner.Terrain;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;

/**
 * The land as the planner sees it, without generating any chunks. Vanilla shapes terrain around the height where its
 * depth function crosses zero, so solving for that gives a smooth estimate for the price of two samples.
 */
final class VanillaTerrain implements Terrain {

    private static final int STEP = 64;
    /** Measured on vanilla: the ground ends up this much above the estimate, give or take two blocks. */
    private static final double BIAS = 3;

    /** Where vanilla's biome bands begin, and the same points on the planner's scale from 0 to 1. */
    private static final double[] HEAT = {-1, -0.45, -0.15, 0.2, 0.55, 1};
    private static final double[] HEAT_SCALE = {0, 0.22, 0.4, 0.58, 0.74, 1};

    private final DensitySampler depth;
    private final DensitySampler temperature;
    private final DensitySampler vegetation;
    private final int seaLevel;

    VanillaTerrain(RandomState random, NoiseGeneratorSettings settings) {
        this.depth = random.getSampler(settings.noiseRouter().depth());
        this.temperature = random.getSampler(settings.noiseRouter().temperature());
        this.vegetation = random.getSampler(settings.noiseRouter().vegetation());
        this.seaLevel = settings.seaLevel();
    }

    /** False for generators that have no usable depth function, such as floating islands. */
    boolean isUsable() {
        float low = sample(depth, 0, 0, 0);
        return low - sample(depth, 0, STEP, 0) > 0.01;
    }

    @Override
    public double height(int x, int z) {
        double low = sample(depth, x, 0, z);
        double slope = (low - sample(depth, x, STEP, z)) / STEP;
        return Math.max(-40, Math.min(300, low / slope + BIAS));
    }

    @Override
    public double temperature(int x, int z) {
        double heat = sample(temperature, x, seaLevel, z);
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
        double wet = Math.max(0, Math.min(1, 0.5 + sample(vegetation, x, seaLevel, z) * 0.6));
        // Vanilla's hottest band is desert however humid it is
        return sample(temperature, x, seaLevel, z) > 0.55 ? Math.min(wet, 0.3) : wet;
    }

    @Override
    public int seaLevel() {
        return seaLevel;
    }

    private static float sample(DensitySampler sampler, int x, int y, int z) {
        return sampler.sampleValue(SamplerContext.EMPTY_UNCACHED, x, y, z);
    }
}
