package io.github.trentmkelly.abandonedcities.planner;

/**
 * A city at the bottom of the deep sea, far from any land. It has nothing in common with the others: no name, no
 * highway, and a plan of its own.
 *
 * @param luck  decides everything about it that is left to chance
 */
public record SunkenCity(int x, int z, long luck) {

    /** From the middle to where the sea bed is untouched again, in blocks. */
    public static final int REACH = 330;

    boolean touches(int minX, int minZ, int maxX, int maxZ) {
        return x + REACH >= minX && x - REACH <= maxX && z + REACH >= minZ && z - REACH <= maxZ;
    }
}
