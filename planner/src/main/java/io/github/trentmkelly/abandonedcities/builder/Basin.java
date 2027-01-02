package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Noise;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.SunkenCity;

/**
 * The ground of a sunken city: an island and two rings of land with trenches between them, in a hollow of the sea bed. Also
 * knows where the city broke. All heights are those of the ground itself, so people would stand one higher.
 */
final class Basin {

    enum Zone {
        ISLAND(0, 50, 16), FIRST_TRENCH(50, 70, Basin.FLOOR), INNER_RING(70, 110, 12), SECOND_TRENCH(110, 150, Basin.FLOOR),
        OUTER_RING(150, 210, 8), LAST_TRENCH(210, 250, Basin.FLOOR), SLOPE(250, SunkenCity.REACH, Basin.FLOOR);

        final int from;
        final int to;
        final int height;

        Zone(int from, int to, int height) {
            this.from = from;
            this.to = to;
            this.height = height;
        }

        boolean isLand() {
            return this == ISLAND || this == INNER_RING || this == OUTER_RING;
        }
    }

    /** The bottom of the trenches. */
    static final int FLOOR = -14;
    /** Half the width of the broken part in radians, for an ordinary {@link Mood}. */
    private static final double BREACH = Math.toRadians(17);
    /** Distance from the middle at which the damage begins. */
    private static final int BLAST = 24;

    final int x;
    final int z;
    final boolean intact;
    private final double breach;
    private final long luck;
    /** The direction in which it broke, in radians from east towards south. */
    final double broken;
    private final Noise rough;
    private final Noise cracks;

    Basin(SunkenCity city, int damage) {
        this.x = city.x();
        this.z = city.z();
        this.luck = city.luck();
        this.intact = damage == Mood.WHOLE;
        this.breach = BREACH * Mood.at(damage, 0, 0.45, 0.7, 1, 1.5, 2.2, 3.2);
        Rand rand = Rand.at(luck, "basin", 0, 0);
        // Between two avenues
        this.broken = Math.toRadians(rand.nextInt(4) * 90 + rand.between(28, 62));
        this.rough = new Noise(rand.nextLong());
        this.cracks = new Noise(rand.nextLong());
    }

    double distance(int atX, int atZ) {
        return Math.hypot(atX - x, atZ - z);
    }

    static Zone zone(double distance) {
        for (Zone zone : Zone.values()) {
            if (distance < zone.to) {
                return zone;
            }
        }
        return null;
    }

    /** From 0 where all is well to 1 where nothing is left. */
    double damage(int atX, int atZ) {
        double distance = distance(atX, atZ);
        if (intact || distance < BLAST || distance > SunkenCity.REACH - 10) {
            return 0;
        }
        double off = Math.abs(Math.IEEEremainder(Math.atan2(atZ - z, atX - x) - broken, Math.PI * 2)) / breach;
        // Ragged edges
        off += rough.fractal(atX / 19.0, atZ / 19.0, 2) * 0.35;
        return Math.clamp((1.05 - off) * 1.6, 0, 1) * Math.min(1, (distance - BLAST) / 26) * Math.min(1, (SunkenCity.REACH - 10 - distance) / 60);
    }

    /** How deep a crack is here, in blocks, or 0. */
    int crack(int atX, int atZ, double damage) {
        if (damage < 0.2) {
            return 0;
        }
        double along = distance(atX, atZ);
        double across = Math.IEEEremainder(Math.atan2(atZ - z, atX - x) - broken, Math.PI * 2) * Math.max(60, along);
        double line = Math.abs(cracks.fractal(across / 17, along / 58, 2));
        double width = 0.1 * damage;
        return line < width ? (int) (4 + 16 * (1 - line / width)) : 0;
    }

    /** Height of the ground, given that of the sea bed that was here before. */
    int ground(int atX, int atZ, int before) {
        double distance = distance(atX, atZ);
        Zone zone = zone(distance);
        double damage = damage(atX, atZ);
        int height;
        if (zone == null) {
            return before;
        } else if (zone.isLand()) {
            height = zone.height - (int) Math.round(damage * (3 + rough.fractal(atX / 9.0, atZ / 9.0, 3) * 7));
        } else if (zone == Zone.SLOPE) {
            double t = (distance - zone.from) / (zone.to - zone.from);
            double ledges = t * t * (3 - 2 * t) + rough.fractal(atX / 34.0, atZ / 34.0, 3) * 0.42 * Math.sin(t * Math.PI);
            height = (int) Math.round(FLOOR + (before - FLOOR) * Math.clamp(ledges, 0, 1));
        } else {
            height = FLOOR + (int) Math.round(Math.max(-1, rough.fractal(atX / 13.0, atZ / 13.0, 3) * 3));
        }
        return Math.max(FLOOR - 4, height - crack(atX, atZ, damage));
    }

    /** From about 0 to 1, in patches a few blocks wide. */
    double patch(int atX, int atZ) {
        return Math.clamp(rough.fractal(atX / 8.0 + 90, atZ / 8.0 - 40, 2) + 0.5, 0, 1);
    }

    /** The same in patches the size of a house. */
    double area(int atX, int atZ) {
        return Math.clamp(cracks.fractal(atX / 41.0 + 70, atZ / 41.0, 3) + 0.5, 0, 1);
    }

    double roll(int atX, int y, int atZ) {
        return Rand.roll(luck, atX, y, atZ);
    }

    /** True on one of the four avenues that run from the edge of the city to its middle. */
    boolean isAvenue(int atX, int atZ, int half) {
        return beside(atX, atZ) <= half;
    }

    /** Distance from the middle of the closest avenue. */
    int beside(int atX, int atZ) {
        return Math.min(Math.abs(atX - x), Math.abs(atZ - z));
    }

    /** How far along the closest avenue this is, from the middle of the city. */
    int along(int atX, int atZ) {
        return Math.max(Math.abs(atX - x), Math.abs(atZ - z));
    }
}
