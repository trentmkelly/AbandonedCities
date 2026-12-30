package io.github.trentmkelly.abandonedcities.planner;

/**
 * The land that Nether cities are founded on. The Nether is one big cave without a surface of its own, so this one is
 * made up: gentle hills, cut by rivers and lakes of lava. Wherever a city stands, its {@link Cavern} makes it real.
 */
public final class NetherTerrain implements Terrain {

    /** Lava fills everything below this height. */
    public static final int SEA = 32;
    /** The bedrock above the Nether is somewhere from here on. */
    public static final int ROOF = 123;
    private static final int PLAIN = 44;
    private static final int BED = 26;
    private static final int HIGHEST = 54;

    private final Noise hills;
    private final Noise heights;
    private final Noise rivers;
    private final Noise lakes;
    private final Noise heat;
    private final Noise damp;

    public NetherTerrain(long seed) {
        Rand rand = Rand.at(seed, "nether_terrain", 0, 0);
        hills = new Noise(rand.nextLong());
        heights = new Noise(rand.nextLong());
        rivers = new Noise(rand.nextLong());
        lakes = new Noise(rand.nextLong());
        heat = new Noise(rand.nextLong());
        damp = new Noise(rand.nextLong());
    }

    @Override
    public double height(int x, int z) {
        double land = PLAIN + hills.fractal(x / 380.0, z / 380.0, 3) * 8 + smooth(0.05, 0.4, heights.fractal(x / 900.0, z / 900.0, 2)) * 7;
        double river = 1 - smooth(0.022, 0.11, Math.abs(rivers.fractal(x / 1000.0, z / 1000.0, 2)));
        double lake = smooth(0.26, 0.44, lakes.fractal(x / 760.0, z / 760.0, 2));
        double lava = Math.max(river, lake);
        return Math.min(HIGHEST, land) * (1 - lava) + BED * lava;
    }

    @Override
    public double temperature(int x, int z) {
        return clamp(0.6 + heat.fractal(x / 5000.0, z / 5000.0, 2) * 0.8);
    }

    @Override
    public double moisture(int x, int z) {
        return clamp(0.5 + damp.fractal(x / 5000.0, z / 5000.0, 2) * 0.9);
    }

    @Override
    public int seaLevel() {
        return SEA;
    }

    static double smooth(double from, double to, double value) {
        double t = clamp((value - from) / (to - from));
        return t * t * (3 - 2 * t);
    }

    static double clamp(double value) {
        return Math.max(0, Math.min(1, value));
    }
}
