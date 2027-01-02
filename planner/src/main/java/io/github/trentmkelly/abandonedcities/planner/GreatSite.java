package io.github.trentmkelly.abandonedcities.planner;

import java.util.List;

/**
 * Something enormous that stands far from any city, and once worked for it.
 *
 * @param turns     clockwise quarter turns; none leaves the front in the south
 * @param floor     the height at which people walk there
 * @param rise      how much higher the land in front of it is than behind it; 0 unless it lies on the side of a mountain
 * @param identity  that of the closest city, or of one that could have been here
 * @param masts     of its power line, if it has one
 * @param luck      decides everything about it that is left to chance
 */
public record GreatSite(Kind kind, int x, int z, int turns, int floor, int rise, Identity identity, List<Mast> masts, long luck) {

    /**
     * A mast of a power line, or whatever is at its end. All positions are seen from the middle of the site, before it is turned.
     *
     * @param turns  clockwise quarter turns, in addition to those of the site
     */
    public record Mast(int x, int z, int turns, boolean last) {
    }

    /** Where the first mast of a power line stands, which belongs to the site itself. */
    public static final int LINE_X = 64;
    public static final int LINE_Z = -75;
    /** How far from a mast anything of its line can be: half of the way to the next, and its feet. */
    private static final int SPAN = 64;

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
        if (x + reach >= minX && x - reach <= maxX && z + reach >= minZ && z - reach <= maxZ) {
            return true;
        }
        for (Mast mast : masts) {
            int[] at = world(mast.x, mast.z);
            if (at[0] + SPAN >= minX && at[0] - SPAN <= maxX && at[1] + SPAN >= minZ && at[1] - SPAN <= maxZ) {
                return true;
            }
        }
        return false;
    }

    GreatSite with(List<Mast> line) {
        return new GreatSite(kind, x, z, turns, floor, rise, identity, List.copyOf(line), luck);
    }

    /** A position after some clockwise quarter turns. */
    public static int[] turn(int x, int z, int turns) {
        return switch (turns) {
            case 1 -> new int[]{-z, x};
            case 2 -> new int[]{-x, -z};
            case 3 -> new int[]{z, -x};
            default -> new int[]{x, z};
        };
    }

    /** Where a position seen from the middle of the site, before it is turned, is in the world. */
    public int[] world(int plannedX, int plannedZ) {
        int[] away = turn(plannedX, plannedZ, turns);
        return new int[]{x + away[0], z + away[1]};
    }

    /** The opposite of {@link #world}. */
    public int[] planned(int worldX, int worldZ) {
        return turn(worldX - x, worldZ - z, (4 - turns) % 4);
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
