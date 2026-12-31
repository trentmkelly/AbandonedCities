package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.planner.Noise;
import io.github.trentmkelly.abandonedcities.planner.Rand;

/**
 * The cavern of a hidden city: a bowl of five terraces under a dome, none of them quite round. Six stairways lead from the edge down to
 * the garden at the bottom and divide the city into as many districts. All heights of the ground are those of the ground itself, so
 * people stand one higher.
 */
final class Hollow {

    /** Where each terrace begins, from 0 in the middle to 1 at the wall, and how high it lies. The first is the garden. */
    private static final double[] FROM = {0, 0.30, 0.47, 0.65, 0.83, 1};
    private static final int[] HEIGHT = {-46, -38, -28, -17, -5};
    static final int TERRACES = HEIGHT.length;
    static final int DISTRICTS = 6;
    static final int APEX = 34;
    /** Height of the cavern at its wall. */
    private static final int EDGE = 15;
    /** Rock that is made sure of behind every surface. */
    static final int SHELL = 4;
    private static final double RADIUS = 176;
    /** Half the width of a stairway, with its parapets. */
    static final int STAIRWAY = 3;
    /** Bed of the lake around the island in the middle. */
    private static final int LAKE_BED = -50;
    static final int WATER = -47;

    final int x;
    final int z;
    /** The direction of the gate, in radians from east towards south. */
    final double gate;
    private final long luck;
    private final Noise shape;
    private final Noise rough;
    private final Noise large;

    /** One column of the cavern. {@code t} runs from 0 in the middle to 1 at the wall, and beyond it into the rock. */
    record Column(double distance, double angle, double t, double radius, int terrace) {

        /** Blocks from the lower edge of its terrace. */
        double fromEdge() {
            return (t - FROM[terrace]) * radius;
        }

        /** Blocks to where the next terrace, or the wall, begins. */
        double toRise() {
            return (FROM[terrace + 1] - t) * radius;
        }
    }

    Hollow(HiddenCity city) {
        this.x = city.x();
        this.z = city.z();
        this.luck = city.luck();
        this.gate = city.towardsHost();
        Rand rand = Rand.at(luck, "hollow", 0, 0);
        this.shape = new Noise(rand.nextLong());
        this.rough = new Noise(rand.nextLong());
        this.large = new Noise(rand.nextLong());
    }

    /** Distance from the middle to the wall in this direction. */
    double radius(double angle) {
        return RADIUS * (1 + 0.15 * shape.fractal(Math.cos(angle) * 1.25 + 7, Math.sin(angle) * 1.25, 2));
    }

    Column column(int atX, int atZ) {
        double dx = atX - x;
        double dz = atZ - z;
        double distance = Math.hypot(dx, dz);
        double angle = Math.atan2(dz, dx);
        double radius = radius(angle);
        double t = distance / radius;
        // Terraces follow the rock instead of a compass, except at the island and the wall
        t += rough.fractal(atX / 44.0, atZ / 44.0, 2) * 0.05 * Math.clamp((t - 0.2) * 8, 0, 1) * Math.clamp((1.02 - t) * 12, 0, 1);
        int terrace = 0;
        while (terrace < TERRACES - 1 && t >= FROM[terrace + 1]) {
            terrace++;
        }
        return new Column(distance, angle, t, radius, terrace);
    }

    static int height(int terrace) {
        return HEIGHT[terrace];
    }

    /** First layer of the rock above, for places inside the cavern. */
    int roof(Column column, int atX, int atZ) {
        double t = Math.min(1, column.t);
        double dome = HEIGHT[TERRACES - 1] + EDGE + (APEX - HEIGHT[TERRACES - 1] - EDGE) * Math.sqrt(1 - t * t);
        double bumps = large.fractal(atX / 21.0, atZ / 21.0, 3) * 5 * Math.clamp((1 - t) * 9, 0.2, 1);
        return (int) Math.round(Math.min(APEX, dome + bumps));
    }

    /** Sideways distance from the closest stairway, in blocks. */
    double besideStairway(int atX, int atZ) {
        double distance = Math.hypot(atX - x, atZ - z);
        double angle = Math.atan2(atZ - z, atX - x) - gate;
        return Math.abs(Math.sin(Math.IEEEremainder(angle, Math.PI * 2 / DISTRICTS))) * distance;
    }

    /** Which of the six districts this is. The gate stands between the last and the first. */
    int district(int atX, int atZ) {
        double turn = Math.IEEEremainder(Math.atan2(atZ - z, atX - x) - gate, Math.PI * 2);
        return Math.min(DISTRICTS - 1, (int) ((turn < 0 ? turn + Math.PI * 2 : turn) / (Math.PI * 2) * DISTRICTS));
    }

    /** The middle of a district, as an angle. */
    double facing(int district) {
        return gate + (district + 0.5) * Math.PI * 2 / DISTRICTS;
    }

    /**
     * Twice the height at which people stand here, so that slabs can be half a step, without anything that was built on it. Stairways take two
     * blocks for each one they climb.
     */
    int steps(Column column, int atX, int atZ) {
        int flat = HEIGHT[column.terrace] * 2 + 2;
        if (column.t >= 1 || column.terrace == TERRACES - 1 || besideStairway(atX, atZ) > STAIRWAY + 0.5) {
            return flat;
        }
        return Math.max(flat, HEIGHT[column.terrace + 1] * 2 + 2 - (int) Math.ceil(column.toRise()));
    }

    /** Bed of the lake, or the garden's own hills. Only for the lowest terrace. */
    int garden(Column column, int atX, int atZ) {
        double shore = Math.abs(column.distance - 27.5) - 6.5 + rough.fractal(atX / 12.0, atZ / 12.0, 2) * 3;
        if (shore < 0) {
            return (int) Math.round(Math.max(LAKE_BED, WATER + shore * 0.8 - 0.4));
        }
        double hills = Math.max(0, large.fractal(atX / 17.0, atZ / 17.0, 2)) * 5 * Math.clamp(shore / 6, 0, 1) * Math.clamp((column.toRise() - 4) / 6, 0, 1);
        return HEIGHT[0] + (column.distance > 34 ? (int) Math.round(hills) : 0);
    }

    /** From about 0 to 1, in patches a few blocks wide. */
    double patch(int atX, int atZ) {
        return Math.clamp(rough.fractal(atX / 8.0 + 90, atZ / 8.0 - 40, 2) + 0.5, 0, 1);
    }

    /** The same in patches the size of a house. */
    double area(int atX, int atZ) {
        return Math.clamp(large.fractal(atX / 37.0 + 70, atZ / 37.0, 3) + 0.5, 0, 1);
    }

    double roll(int atX, int y, int atZ) {
        return Rand.roll(luck, atX, y, atZ);
    }
}
