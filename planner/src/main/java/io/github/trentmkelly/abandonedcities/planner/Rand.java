package io.github.trentmkelly.abandonedcities.planner;

/**
 * Small deterministic random source. Always create one from the world seed, a salt naming the decision,
 * and the coordinates it is about, so that results never depend on the order things are asked for.
 */
public final class Rand {

    private long state;

    private Rand(long state) {
        this.state = state;
    }

    public static Rand at(long seed, String salt, int x, int z) {
        return new Rand(hash(seed ^ saltHash(salt), x, z));
    }

    public static long hash(long seed, int x, int z) {
        return mix(mix(mix(seed) ^ (x * 0x9e3779b97f4a7c15L)) ^ (z * 0xc2b2ae3d27d4eb4fL));
    }

    /** A single roll for one block, in [0, 1). */
    public static double roll(long seed, int x, int y, int z) {
        return (mix(hash(seed, x, z) ^ (y * 0xd6e8feb86659fd93L)) >>> 11) * 0x1.0p-53;
    }

    private static long saltHash(String salt) {
        long hash = 0xcbf29ce484222325L;
        for (int i = 0; i < salt.length(); i++) {
            hash = (hash ^ salt.charAt(i)) * 0x100000001b3L;
        }
        return hash;
    }

    private static long mix(long v) {
        v = (v ^ (v >>> 30)) * 0xbf58476d1ce4e5b9L;
        v = (v ^ (v >>> 27)) * 0x94d049bb133111ebL;
        return v ^ (v >>> 31);
    }

    public long nextLong() {
        state += 0x9e3779b97f4a7c15L;
        return mix(state);
    }

    /** In [0, 1). */
    public double nextDouble() {
        return (nextLong() >>> 11) * 0x1.0p-53;
    }

    /** In [min, max). */
    public double between(double min, double max) {
        return min + nextDouble() * (max - min);
    }

    /** In [0, bound). */
    public int nextInt(int bound) {
        return (int) (nextDouble() * bound);
    }

    public boolean chance(double probability) {
        return nextDouble() < probability;
    }
}
