package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.planner.Islands;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;

/** The islands of the End as the game is going to make them, without generating any chunks. */
final class VanillaIslands implements Islands {

    private final DensitySampler density;
    /** What vanilla places biomes by here, which is also where its islands come from. */
    private final DensitySampler mass;

    VanillaIslands(RandomState random, NoiseGeneratorSettings settings) {
        this.density = random.getSampler(settings.noiseRouter().finalDensity());
        this.mass = random.getSampler(settings.noiseRouter().erosion());
    }

    @Override
    public double mass(int x, int z) {
        return mass.sampleValue(SamplerContext.EMPTY_UNCACHED, x, 0, z);
    }

    @Override
    public float[] density(int minX, int minZ, int countX, int countZ) {
        DensityVolume volume = new DensityVolume(countX, LAYERS, countZ, minX, 0, minZ, STEP, RISE, STEP);
        DensityBuffer buffer = DensityBuffer.createUnpooled(volume.size());
        density.sampleVolume(SamplerContext.EMPTY_UNCACHED, buffer, volume);
        float[] result = new float[countX * countZ * LAYERS];
        for (int i = 0; i < countX; i++) {
            for (int k = 0; k < countZ; k++) {
                for (int j = 0; j < LAYERS; j++) {
                    result[(i * countZ + k) * LAYERS + j] = buffer.get(volume.indexUnchecked(i, j, k));
                }
            }
        }
        return result;
    }
}
