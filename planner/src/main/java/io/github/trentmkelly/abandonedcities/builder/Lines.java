package io.github.trentmkelly.abandonedcities.builder;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Finds the nearest of many line segments quickly, by filing them under the squares they pass near. */
final class Lines<T> {

    private static final int SQUARE = 32;

    /** A segment, with the distance along its whole line at which it starts. */
    record Segment<T>(T owner, int index, double x1, double z1, double x2, double z2, double start) {

        double length() {
            return Math.hypot(x2 - x1, z2 - z1);
        }
    }

    /**
     * @param across  distance from the line, negative on its left
     * @param t       how far along the segment, from 0 to 1
     */
    record Hit<T>(Segment<T> segment, double across, double t) {

        double along() {
            return segment.start + t * segment.length();
        }
    }

    private final int reach;
    private final Map<Long, List<Segment<T>>> squares = new HashMap<>();

    /** @param reach  furthest distance at which lines must be found */
    Lines(int reach) {
        this.reach = reach;
    }

    void add(Segment<T> segment) {
        int minX = square(Math.min(segment.x1, segment.x2) - reach);
        int maxX = square(Math.max(segment.x1, segment.x2) + reach);
        int minZ = square(Math.min(segment.z1, segment.z2) - reach);
        int maxZ = square(Math.max(segment.z1, segment.z2) + reach);
        for (int x = minX; x <= maxX; x++) {
            for (int z = minZ; z <= maxZ; z++) {
                squares.computeIfAbsent(key(x, z), k -> new ArrayList<>()).add(segment);
            }
        }
    }

    List<Segment<T>> near(double x, double z) {
        return squares.getOrDefault(key(square(x), square(z)), List.of());
    }

    Hit<T> nearest(double x, double z) {
        return nearest(near(x, z), x, z);
    }

    static <T> Hit<T> nearest(List<Segment<T>> segments, double x, double z) {
        Hit<T> best = null;
        for (Segment<T> s : segments) {
            Hit<T> hit = hit(s, x, z);
            if (best == null || Math.abs(hit.across) < Math.abs(best.across)) {
                best = hit;
            }
        }
        return best;
    }

    static <T> Hit<T> hit(Segment<T> s, double x, double z) {
        double dx = s.x2 - s.x1;
        double dz = s.z2 - s.z1;
        double length = dx * dx + dz * dz;
        double t = length == 0 ? 0 : Math.max(0, Math.min(1, ((x - s.x1) * dx + (z - s.z1) * dz) / length));
        double distance = Math.hypot(s.x1 + dx * t - x, s.z1 + dz * t - z);
        double turn = dx * (z - s.z1) - dz * (x - s.x1);
        return new Hit<>(s, turn < 0 ? -distance : distance, t);
    }

    private static int square(double v) {
        return Math.floorDiv((int) Math.floor(v), SQUARE);
    }

    private static long key(int x, int z) {
        return ((long) x << 32) ^ (z & 0xffffffffL);
    }
}
