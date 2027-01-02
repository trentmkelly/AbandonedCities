package io.github.trentmkelly.abandonedcities.planner;

/**
 * Something enormous that stands far from any city, and once worked for it.
 *
 * @param turns     clockwise quarter turns; none leaves the front in the south
 * @param floor     the height at which people walk there
 * @param rise      how much higher the land in front of it is than behind it; 0 unless it lies on the side of a mountain
 * @param identity  that of the closest city, or of one that could have been here
 * @param luck      decides everything about it that is left to chance
 */
public record GreatSite(Kind kind, int x, int z, int turns, int floor, int rise, Identity identity, long luck) {

    /** What the land has to be like. */
    enum Land { LEVEL, SHORE, MOUNTAIN, DEEP_SEA }

    public enum Kind {
        POWER_STATION("Power station", 155, Land.LEVEL, 1),
        MINE("Mine", 170, Land.LEVEL, 2.5),
        OBSERVATORY("Observatory", 135, Land.LEVEL, 1),
        LABORATORY("Laboratory", 145, Land.LEVEL, 1),
        LAUNCH_SITE("Launch site", 160, Land.LEVEL, 1),
        PARK("Amusement park", 138, Land.LEVEL, 1),
        GLASSHOUSES("Glasshouses", 126, Land.LEVEL, 0.7),
        DRILL("Drill", 76, Land.LEVEL, 0.2),
        RESORT("Mountain resort", 165, Land.MOUNTAIN, 1.5),
        WRECKS("Wrecks", 120, Land.SHORE, 0.3),
        SEA_PLATFORM("Sea platform", 110, Land.DEEP_SEA, 0.7);

        public final String title;
        /** From its middle to the furthest thing that was built there. */
        public final int radius;
        final Land land;
        /** How likely it is, compared to others that would fit. */
        final double weight;

        Kind(String title, int radius, Land land, double weight) {
            this.title = title;
            this.radius = radius;
            this.land = land;
            this.weight = weight;
        }
    }

    /** How far around it the land was shaped so that it meets the wild again. */
    public static final int SLOPE = 60;

    public int reach() {
        return kind.land == Land.DEEP_SEA ? kind.radius : kind.radius + SLOPE;
    }

    boolean touches(int minX, int minZ, int maxX, int maxZ) {
        int reach = reach();
        return x + reach >= minX && x - reach <= maxX && z + reach >= minZ && z - reach <= maxZ;
    }

    /** The furthest that anything of any kind can reach. */
    static int furthest() {
        int most = 0;
        for (Kind kind : Kind.values()) {
            most = Math.max(most, kind.radius);
        }
        return most + SLOPE;
    }
}
