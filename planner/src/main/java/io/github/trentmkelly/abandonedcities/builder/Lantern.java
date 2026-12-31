package io.github.trentmkelly.abandonedcities.builder;

/**
 * The sun of a hidden city: a ball of light that hangs from the roof. A shutter turns towards each district. Some of them are closed.
 * Whatever this says about a position is as true in a finished world as it is while that is being made, so that the shutters can still be opened later.
 */
final class Lantern {

    static final int Y = 6;
    static final int RADIUS = 11;
    private static final int RING = 17;
    /** The stem goes this far into the rock. */
    private static final int ANCHOR = 3;
    static final String SHUTTER = "waxed_oxidized_cut_copper";
    static final String PATTERN = "waxed_oxidized_chiseled_copper";

    private final Hollow hollow;
    /** One bit for each district that still has its light. */
    private final int lit;

    Lantern(Hollow hollow, int lit) {
        this.hollow = hollow;
        this.lit = lit;
    }

    boolean isLit(int district) {
        return (lit >> district & 1) == 1;
    }

    boolean contains(int x, int z) {
        return Math.hypot(x - hollow.x, z - hollow.z) <= RING + 1.5;
    }

    /** The district whose shutter would cover this place, or -1. */
    int shutter(int x, int y, int z) {
        double flat = Math.hypot(x - hollow.x, z - hollow.z);
        double off = Math.hypot(flat, y - Y);
        // Caps stay open at both ends, and ribs stand between the shutters
        return off > RADIUS + 0.5 && off <= RADIUS + 1.6 && Math.abs(y - Y) < RADIUS - 2 && hollow.besideStairway(x, z) > 0.8 ? hollow.district(x, z) : -1;
    }

    /** Null for whatever hangs around it. */
    String blockAt(int x, int y, int z, int roof) {
        int dx = x - hollow.x;
        int dz = z - hollow.z;
        double flat = Math.hypot(dx, dz);
        double off = Math.hypot(flat, y - Y);
        if (off <= RADIUS + 0.5) {
            // It is hollow, because nobody can see that it is
            return off < RADIUS - 1.6 ? off < 2.4 ? "shroomlight" : "ochre_froglight[axis=y]" : lit == 0 ? "honeycomb_block" : hollow.roll(x, y, z) < 0.2 ? "shroomlight" : "ochre_froglight[axis=y]";
        }
        int shutter = shutter(x, y, z);
        if (shutter >= 0) {
            return isLit(shutter) ? null : (y - Y) % 5 == 0 ? PATTERN : SHUTTER;
        }
        if (off <= RADIUS + 1.6) {
            return Math.abs(y - Y) >= RADIUS - 2 && flat > 5 || Math.abs(y - Y) < RADIUS - 2 ? "waxed_cut_copper" : null;
        }
        // The sign of the old city, in metal, around the light: one ring lies level and one stands in the way of the gate
        double sideways = Math.abs(-dx * Math.sin(hollow.gate) + dz * Math.cos(hollow.gate));
        double upright = Math.hypot(dx * Math.cos(hollow.gate) + dz * Math.sin(hollow.gate), y - Y);
        if (Math.abs(flat - RING) < 0.72 && y == Y || sideways < 0.75 && Math.abs(upright - RING) < 0.72) {
            return Math.floorMod(x + y * 3 + z, 9) == 0 ? "ochre_froglight[axis=y]" : "waxed_copper_block";
        }
        // Spokes, and the stem
        if (y == Y && flat < RING && hollow.besideStairway(x, z) < 0.55) {
            return "waxed_copper_grate";
        }
        if (y > Y && y < roof + ANCHOR && flat < 2.4 + Math.pow(Math.max(0, y - 24) / 6.0, 2)) {
            return flat < 1.2 ? "ochre_froglight[axis=y]" : (y & 3) == 0 ? "waxed_chiseled_copper" : "waxed_cut_copper";
        }
        return null;
    }
}
