package io.github.trentmkelly.abandonedcities.planner;

/**
 * Land that hangs in the void, as in the End. The game works out how solid it is at the corners of boxes of
 * {@value #STEP} by {@value #RISE} by {@value #STEP} blocks and blends in between, so whoever knows the corners knows
 * every block. A bridge between two islands can then be planned from one edge to the other before either exists.
 */
public interface Islands extends Terrain {

    int STEP = 8;
    int RISE = 4;
    /** Corners above each other, from the bottom of the world up. */
    int LAYERS = 33;
    /** Where {@link #mass} is above this, there is more likely land than not. */
    double SHORE = -0.08;

    /** Roughly how thick the land is here. Much cheaper than {@link #density}. */
    double mass(int x, int z);

    /**
     * How solid the land is, more than 0 for solid, for each corner at {@code (x * countZ + z) * LAYERS + y}.
     *
     * @param minX  a multiple of {@link #STEP}, and so is {@code minZ}
     */
    float[] density(int minX, int minZ, int countX, int countZ);

    @Override
    default double height(int x, int z) {
        return mass(x, z) > SHORE ? 60 : 0;
    }

    @Override
    default double temperature(int x, int z) {
        return 0.5;
    }

    @Override
    default double moisture(int x, int z) {
        return 0;
    }

    @Override
    default int seaLevel() {
        return 0;
    }
}
