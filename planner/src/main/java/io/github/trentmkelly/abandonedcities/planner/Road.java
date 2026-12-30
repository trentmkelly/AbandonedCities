package io.github.trentmkelly.abandonedcities.planner;

import java.util.List;

/** A road through open country, with a height that follows the land as far as the grade limit allows. */
public record Road(List<Point> points) {

    /** The steepest a highway gets, in blocks up per block along. */
    public static final double MAX_GRADE = 0.08;

    public enum Kind { GROUND, BRIDGE, VIADUCT, TUNNEL }

    /** @param y height of the road surface */
    public record Point(int x, int z, double y, Kind kind) {
    }

    public Road {
        points = List.copyOf(points);
    }

    public double length() {
        double total = 0;
        for (int i = 1; i < points.size(); i++) {
            total += distance(points.get(i - 1), points.get(i));
        }
        return total;
    }

    /** Share of the points that are of this kind. */
    public double share(Kind kind) {
        return points.stream().filter(p -> p.kind() == kind).count() / (double) points.size();
    }

    static double distance(Point a, Point b) {
        return Math.hypot((double) a.x() - b.x(), (double) a.z() - b.z());
    }
}
