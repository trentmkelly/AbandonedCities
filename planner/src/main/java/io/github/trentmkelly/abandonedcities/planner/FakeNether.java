package io.github.trentmkelly.abandonedcities.planner;

/** Stand-in for the caves of the Nether in previews and tests: a lava sea, a ragged ceiling, and walls in between. */
public final class FakeNether {

    private final Noise floors;
    private final Noise roofs;
    private final Noise walls;

    public FakeNether(long seed) {
        Rand rand = Rand.at(seed, "fake_nether", 0, 0);
        floors = new Noise(rand.nextLong());
        roofs = new Noise(rand.nextLong());
        walls = new Noise(rand.nextLong());
    }

    /** The first and the last layer of the cave here. There is none if they are the wrong way around. */
    public int[] caveAt(int x, int z) {
        double floor = 34 + floors.fractal(x / 70.0, z / 70.0, 3) * 30;
        double roof = 88 + roofs.fractal(x / 60.0, z / 60.0, 3) * 40;
        double wall = NetherTerrain.smooth(0.02, 0.2, walls.fractal(x / 110.0, z / 110.0, 3)) * 70;
        return new int[]{(int) Math.max(6, floor + wall), (int) Math.min(118, roof - wall)};
    }

    public String blockAt(int[] cave, int y) {
        return y < 1 || y > 126 ? "bedrock" : y < cave[0] || y > cave[1] ? "netherrack" : y < NetherTerrain.SEA ? "lava" : "air";
    }
}
