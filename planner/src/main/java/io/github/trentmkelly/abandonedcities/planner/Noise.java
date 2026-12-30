package io.github.trentmkelly.abandonedcities.planner;

/** Seeded 2D gradient noise, roughly in [-1, 1]. */
public final class Noise {

    private final long seed;

    public Noise(long seed) {
        this.seed = seed;
    }

    public double sample(double x, double z) {
        int x0 = (int) Math.floor(x);
        int z0 = (int) Math.floor(z);
        double fx = x - x0;
        double fz = z - z0;
        double u = fade(fx);
        double v = fade(fz);
        double north = lerp(u, gradient(x0, z0, fx, fz), gradient(x0 + 1, z0, fx - 1, fz));
        double south = lerp(u, gradient(x0, z0 + 1, fx, fz - 1), gradient(x0 + 1, z0 + 1, fx - 1, fz - 1));
        return lerp(v, north, south) * 1.5;
    }

    /** Several octaves of noise, each half as strong and twice as fine as the last. */
    public double fractal(double x, double z, int octaves) {
        double total = 0;
        double range = 0;
        double amplitude = 1;
        for (int i = 0; i < octaves; i++) {
            total += sample(x + i * 37.7, z - i * 91.3) * amplitude;
            range += amplitude;
            amplitude *= 0.5;
            x *= 2;
            z *= 2;
        }
        return total / range;
    }

    private double gradient(int x, int z, double dx, double dz) {
        double angle = (Rand.hash(seed, x, z) >>> 11) * 0x1.0p-53 * Math.PI * 2;
        return Math.cos(angle) * dx + Math.sin(angle) * dz;
    }

    private static double fade(double t) {
        return t * t * t * (t * (t * 6 - 15) + 10);
    }

    private static double lerp(double t, double a, double b) {
        return a + t * (b - a);
    }
}
