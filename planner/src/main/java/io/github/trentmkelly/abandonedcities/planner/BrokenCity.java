package io.github.trentmkelly.abandonedcities.planner;

/**
 * A city far out in the End, spread over the islands around one place. Like the ones under the sea and below the ground it has no name and
 * nothing in common with ordinary cities.
 *
 * @param luck  decides everything about it that is left to chance
 */
public record BrokenCity(int x, int z, long luck) {

    /** Nothing of it is further from the middle than this, in blocks, along either axis. */
    public static final int REACH = 320;

    boolean touches(int minX, int minZ, int maxX, int maxZ) {
        return x + REACH >= minX && x - REACH <= maxX && z + REACH >= minZ && z - REACH <= maxZ;
    }
}
