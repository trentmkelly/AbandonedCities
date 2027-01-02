package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.List;

/**
 * What is left of a building that came down altogether: a heap of what it was made of, and in it a few pieces of wall that still
 * stand. All heights are counted from its ground floor.
 */
final class Rubble {

    /** Something burns below the surface of a heap. Smoke rises through whatever lies on top of it. */
    private static final String EMBERS = "campfire[lit=true]";
    private static final String BIG_EMBERS = "campfire[lit=true,signal_fire=true]";

    /** Whatever else is in a heap or beside it, besides the building itself. */
    static final List<String> OTHERS = List.of(EMBERS, BIG_EMBERS, "hay_block", "magma_block", "gravel", "gray_concrete_powder", "iron_bars", "smooth_basalt", "coal_block",
            "blackstone", "packed_mud", "blackstone_slab", "blackstone_stairs[facing=north]", "blackstone_stairs[facing=east]");

    private final Decay decay;
    /** Where pieces still stand: x, z, their height and how steeply they fall off to all sides. */
    private final double[][] shards;
    /** Where smoke rises, as x and z. */
    private final int[][] fires;
    private final boolean big;

    /**
     * @param corners  places where something may still stand, the best first
     * @param middle   places inside of the heap where something may still burn
     * @param height   what it once was, in blocks
     */
    Rubble(Decay decay, Rand rand, int[][] corners, int[][] middle, int height) {
        this.decay = decay;
        this.big = height > 20;
        boolean flat = decay.damage == Mood.RUBBLE;
        int standing = Math.min(corners.length, height < 6 ? rand.nextInt(2) : 1 + rand.nextInt(3));
        this.shards = new double[standing][];
        for (int i = 0; i < standing; i++) {
            double tall = 3 + rand.nextDouble() * (i == 0 ? 1 : rand.nextDouble()) * Math.min(height * (flat ? 0.6 : 0.8), flat ? 24 : 38) + (flat ? 0 : 2);
            shards[i] = new double[]{corners[i][0], corners[i][1], tall, rand.between(1.1, 2.6)};
        }
        // Some have burned out by now
        int burning = decay.smoke <= 0 ? 0 : rand.chance(decay.smoke) ? big && rand.chance(0.5) ? 2 : 1 : 0;
        this.fires = new int[Math.min(burning, middle.length)][];
        for (int i = 0; i < fires.length; i++) {
            fires[i] = middle[i];
        }
    }

    /** How many layers of rubble lie here, if this much of it would if it were spread evenly. */
    int heap(int x, int z, double even) {
        for (int[] fire : fires) {
            // Deep enough to hide it
            if (Math.abs(x - fire[0]) + Math.abs(z - fire[1]) <= 1) {
                return Math.max(3, (int) Math.round(even * 1.2));
            }
        }
        double rough = decay.patch(x * 1.4 + 210, z * 1.4 - 90);
        return Math.max(0, (int) Math.round(even * (0.15 + rough * 1.7) + decay.roll(x, 41, z) * 0.5 - 0.35));
    }

    /** Up to which height everything is still where it was. */
    int standing(int x, int z, boolean wall) {
        double most = wall ? decay.patch(x * 2.1 - 70, z * 2.1 + 130) * 9 - 3.2 : 0;
        for (double[] shard : shards) {
            most = Math.max(most, shard[2] - shard[3] * Math.hypot(x - shard[0], z - shard[1]) + decay.patch(x * 2, z * 2) * 4 - 2);
        }
        return (int) Math.round(most);
    }

    /** The highest that anything can be here. */
    int top(double even) {
        double most = even * 1.9 + 3;
        for (double[] shard : shards) {
            most = Math.max(most, shard[2] + 3);
        }
        return (int) Math.ceil(most) + 1;
    }

    /**
     * A block of the heap.
     *
     * @param layer  counted from the ground, below {@code heap}
     * @param own    what this building was mostly made of
     */
    String block(int x, int y, int z, int layer, int heap, Palette palette, String... own) {
        for (int[] fire : fires) {
            if (x == fire[0] && z == fire[1] && layer >= heap - 3) {
                return layer == heap - 1 ? "blackstone_slab" : layer == heap - 2 ? big ? BIG_EMBERS : EMBERS : "hay_block";
            }
        }
        double roll = decay.roll(x, y, z);
        boolean surface = layer == heap - 1;
        if (decay.smoke > 0 && roll > 0.9 && decay.patch(x * 1.9 + 60, z * 1.9) > 0.66) {
            return "magma_block";
        }
        if (surface && roll < 0.2) {
            // Slabs and steps, so that heaps are not as sharp as stairs
            return roll < 0.11 ? palette.cobblesSlab() : roll < 0.15 ? palette.pavingSlab() : roll < 0.16 ? "blackstone_slab" : roll < 0.175 ? "iron_bars"
                    : "blackstone_stairs[facing=" + (roll < 0.187 ? "north" : "east") + "]";
        }
        if (surface && roll < 0.45) {
            // Dust and small pieces lie on top of everything
            return decay.wear(roll < 0.34 ? "gravel" : palette.cobbles(), x, y, z);
        }
        // What lay together still does, more or less
        double kind = (decay.patch(x * 1.2 + y * 2 + 500, z * 1.2 - y * 2) - 0.5) * 1.5 + 0.5 + (decay.roll(x, y + 400, z) - 0.5) * 0.42;
        String block = kind < 0.3 ? "gravel" : kind < 0.44 ? palette.cobbles() : kind < 0.7 ? own[0] : kind < 0.78 ? own[own.length - 1]
                : kind < 0.9 ? palette.foundation() : kind < 0.97 ? palette.floor() : "gray_concrete_powder";
        return decay.wear(block, x, y, z);
    }
}
