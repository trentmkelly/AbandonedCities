package io.github.trentmkelly.abandonedcities.planner;

/**
 * A city in a cavern deep below the land. The people in the city above it either did not know, or did not say.
 *
 * @param luck  decides everything about it that is left to chance
 * @param host  the ordinary city whose subway has one platform too many
 */
public record HiddenCity(int x, int z, long luck, City host) {

    /** From the middle to where the rock is untouched again, in blocks. */
    public static final int REACH = 236;
    /** Highest layer of its cavern, including the rock that was sealed above it. */
    public static final int ROOF = 42;

    boolean touches(int minX, int minZ, int maxX, int maxZ) {
        return x + REACH >= minX && x - REACH <= maxX && z + REACH >= minZ && z - REACH <= maxZ;
    }

    /** The direction of the city above, in radians from east towards south. The gate lies on that side. */
    public double towardsHost() {
        return Math.atan2(host.z() - z, host.x() - x);
    }
}
