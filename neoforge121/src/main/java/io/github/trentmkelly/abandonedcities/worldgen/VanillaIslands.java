package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.planner.Islands;
import net.minecraft.world.level.levelgen.DensityFunction;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.RandomState;

/** In 1.21.1 the End noise router samples individual corners of each interpolation cell. */
final class VanillaIslands implements Islands {
    private final DensityFunction density;
    private final DensityFunction mass;

    VanillaIslands(RandomState random, NoiseGeneratorSettings settings) {
        density = random.router().finalDensity();
        mass = random.router().erosion();
    }

    static boolean fits(NoiseGeneratorSettings settings) {
        return settings.noiseSettings().minY() == 0 && settings.noiseSettings().height() == (LAYERS - 1) * RISE;
    }

    @Override
    public double mass(int x, int z) {
        return mass.compute(new DensityFunction.SinglePointContext(x, 0, z));
    }

    @Override
    public float[] density(int minX, int minZ, int countX, int countZ) {
        float[] samples = new float[countX * countZ * LAYERS];
        int index = 0;
        for (int x = 0; x < countX; x++) {
            for (int z = 0; z < countZ; z++) {
                for (int y = 0; y < LAYERS; y++) {
                    samples[index++] = (float) density.compute(new DensityFunction.SinglePointContext(
                            minX + x * STEP, y * RISE, minZ + z * STEP));
                }
            }
        }
        return samples;
    }
}
