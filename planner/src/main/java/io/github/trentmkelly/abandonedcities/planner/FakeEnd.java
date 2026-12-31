package io.github.trentmkelly.abandonedcities.planner;

/** Stands in for the End where the game is not running, such as in tests. Shaped by the same rules, and measured to have as much land, as rugged. */
public final class FakeEnd implements Islands {

    /** Width of the squares of which each may be the middle of an island. */
    private static final int SQUARE = 16;
    private static final int NEAR = 12;
    private static final double CHANCE = 0.0125;
    /** No islands but the central one are closer to the middle of the world than this. */
    private static final int EMPTY = 1024;
    private static final double ROUGH = 0.95;

    private final long seed;
    private final Noise noise;

    public FakeEnd(long seed) {
        this.seed = seed;
        this.noise = new Noise(Rand.at(seed, "fake_end", 0, 0).nextLong());
    }

    @Override
    public double mass(int x, int z) {
        int cx = Math.floorDiv(x, SQUARE);
        int cz = Math.floorDiv(z, SQUARE);
        double best = -100;
        for (int dx = -NEAR; dx <= NEAR; dx++) {
            for (int dz = -NEAR; dz <= NEAR; dz++) {
                int ix = cx + dx;
                int iz = cz + dz;
                if (Math.hypot(ix, iz) * SQUARE > EMPTY && Rand.roll(seed, ix, 77, iz) < CHANCE) {
                    double steep = (Math.abs(ix) * 3439.0 + Math.abs(iz) * 147.0) % 13 + 9;
                    double distance = Math.hypot(ix * SQUARE - Math.floorDiv(x, STEP) * STEP, iz * SQUARE - Math.floorDiv(z, STEP) * STEP) / STEP;
                    best = Math.max(best, Math.min(80, 100 - distance * steep));
                }
            }
        }
        return (best - 8) / 128;
    }

    @Override
    public float[] density(int minX, int minZ, int countX, int countZ) {
        float[] result = new float[countX * countZ * LAYERS];
        for (int i = 0; i < countX; i++) {
            for (int k = 0; k < countZ; k++) {
                int x = minX + i * STEP;
                int z = minZ + k * STEP;
                double mass = mass(x, z);
                for (int j = 0; j < LAYERS; j++) {
                    int y = j * RISE;
                    double solid = mass + noise.fractal((x + y * 0.8) / 62, (z - y * 0.6) / 62, 3) * ROUGH;
                    double high = Math.clamp((312 - y) / 256.0, 0, 1);
                    double low = Math.clamp((y - 4) / 28.0, 0, 1);
                    solid = -23.4375 + (solid + 23.4375) * high;
                    result[(i * countZ + k) * LAYERS + j] = (float) (-0.234375 + (solid + 0.234375) * low);
                }
            }
        }
        return result;
    }

    /** Which blocks of a chunk are rock, for each column at {@code x + z * 16}, from the bottom of the world up. */
    public boolean[][] chunk(int minX, int minZ) {
        int corners = 16 / STEP + 1;
        float[] density = density(minX, minZ, corners, corners);
        boolean[][] rock = new boolean[256][(LAYERS - 1) * RISE];
        for (int i = 0; i < 256; i++) {
            for (int y = 0; y < rock[i].length; y++) {
                double solid = 0;
                for (int corner = 0; corner < 8; corner++) {
                    double fx = part(i % 16, STEP, corner & 1);
                    double fy = part(y, RISE, corner >> 1 & 1);
                    double fz = part(i / 16, STEP, corner >> 2);
                    int at = ((i % 16 / STEP + (corner & 1)) * corners + i / 16 / STEP + (corner >> 2)) * LAYERS + y / RISE + (corner >> 1 & 1);
                    solid += fx * fy * fz * density[at];
                }
                rock[i][y] = solid > 0;
            }
        }
        return rock;
    }

    /** How much the corner before or after this place counts. */
    private static double part(int at, int step, int after) {
        double t = at % step / (double) step;
        return after == 1 ? t : 1 - t;
    }
}
