package io.github.trentmkelly.abandonedcities.planner;

/**
 * What the planner may know about the land. In the game this will wrap vanilla's rough surface estimate.
 * Implementations must be pure functions of position, and safe to call from several threads.
 */
public interface Terrain {

    /** Height of solid ground, including the sea or river bed. */
    double height(int x, int z);

    /** 0 is freezing, 1 is desert heat. */
    double temperature(int x, int z);

    /** 0 is bone dry, 1 is swamp or jungle. */
    double moisture(int x, int z);

    int seaLevel();

    default boolean isWater(int x, int z) {
        return height(x, z) < seaLevel();
    }
}
