package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.planner.Islands;
import net.minecraft.world.level.levelgen.DensityFunction;
import net.minecraft.world.level.levelgen.RandomState;

/** The islands of the End as the game is going to make them, without generating any chunks. */
final class VanillaIslands implements Islands {

    private final DensityFunction density;
    /** What vanilla places biomes by here, which is also where its islands come from. */
    private final DensityFunction mass;

    VanillaIslands(RandomState random) {
        this.density = random.router().finalDensity();
        this.mass = random.router().erosion();
    }

    @Override
    public double mass(int x, int z) {
        return mass.compute(new DensityFunction.SinglePointContext(x, 0, z));
    }

    @Override
    public float[] density(int minX, int minZ, int countX, int countZ) {
        float[] result = new float[countX * countZ * LAYERS];
        int next = 0;
        for (int i = 0; i < countX; i++) {
            for (int k = 0; k < countZ; k++) {
                for (int j = 0; j < LAYERS; j++) {
                    result[next++] = (float) density.compute(new DensityFunction.SinglePointContext(minX + i * STEP, j * RISE, minZ + k * STEP));
                }
            }
        }
        return result;
    }
}
