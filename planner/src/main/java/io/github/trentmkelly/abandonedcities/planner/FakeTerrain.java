package io.github.trentmkelly.abandonedcities.planner;

/** Stand-in landscape for previews and tests: continents, plains, mountain ranges and rivers. */
public final class FakeTerrain implements Terrain {

    private static final int SEA = 63;

    private final Noise continents;
    private final Noise ranges;
    private final Noise ridges;
    private final Noise hills;
    private final Noise rivers;
    private final Noise heat;
    private final Noise rain;

    public FakeTerrain(long seed) {
        Rand rand = Rand.at(seed, "fake_terrain", 0, 0);
        continents = new Noise(rand.nextLong());
        ranges = new Noise(rand.nextLong());
        ridges = new Noise(rand.nextLong());
        hills = new Noise(rand.nextLong());
        rivers = new Noise(rand.nextLong());
        heat = new Noise(rand.nextLong());
        rain = new Noise(rand.nextLong());
    }

    @Override
    public double height(int x, int z) {
        double land = continents.fractal(x / 5200.0, z / 5200.0, 5) + 0.16;
        double inland = smooth(0.0, 0.22, land);
        double base = land < 0 ? SEA + Math.max(-38, land * 190) : SEA + 2 + inland * 10;

        double mountainous = smooth(0.08, 0.42, ranges.fractal(x / 4300.0, z / 4300.0, 2)) * inland;
        double ridge = 1 - Math.abs(ridges.fractal(x / 1150.0, z / 1150.0, 4)) * 2.2;
        double height = base
                + (hills.fractal(x / 620.0, z / 620.0, 4) + 0.35) * 16 * inland
                + Math.max(0, ridge) * 105 * mountainous;

        // Rivers follow the zero line of a noise field and fade out in high mountains
        double river = Math.abs(rivers.fractal(x / 2900.0, z / 2900.0, 3));
        double valley = 1 - smooth(0.012, 0.075, river);
        double carve = valley * (1 - mountainous * 0.75) * smooth(-0.02, 0.04, land);
        return height + (SEA - 6 - height) * carve * (height > SEA - 6 ? 1 : 0);
    }

    @Override
    public double temperature(int x, int z) {
        return clamp(0.5 + heat.fractal(x / 7600.0, z / 7600.0, 3) * 0.95 - Math.max(0, height(x, z) - 110) / 260);
    }

    @Override
    public double moisture(int x, int z) {
        return clamp(0.5 + rain.fractal(x / 6100.0, z / 6100.0, 3) * 0.95);
    }

    @Override
    public int seaLevel() {
        return SEA;
    }

    private static double smooth(double from, double to, double value) {
        double t = clamp((value - from) / (to - from));
        return t * t * (3 - 2 * t);
    }

    private static double clamp(double value) {
        return Math.max(0, Math.min(1, value));
    }
}
