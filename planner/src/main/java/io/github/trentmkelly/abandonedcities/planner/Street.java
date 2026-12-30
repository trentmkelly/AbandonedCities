package io.github.trentmkelly.abandonedcities.planner;

import java.util.List;

/** The centre line of a street inside a city. */
public record Street(Kind kind, List<Vec> points) {

    /** Listed from least to most important; where two meet, the later one shows. */
    public enum Kind {
        LANE(5, 0), STREET(7, 2), CANAL(9, 2), AVENUE(11, 3), HIGHWAY(13, 3), GRAND_AVENUE(23, 5);

        /** Width of the carriageway, in blocks. */
        public final int width;
        /** Width of the pavement on each side, in blocks. */
        public final int pavement;

        Kind(int width, int pavement) {
            this.width = width;
            this.pavement = pavement;
        }
    }

    public record Vec(double x, double z) {

        double distanceTo(Vec other) {
            return distanceTo(other.x, other.z);
        }

        double distanceTo(double ox, double oz) {
            return Math.sqrt((x - ox) * (x - ox) + (z - oz) * (z - oz));
        }
    }

    public Street {
        points = List.copyOf(points);
    }

    public double length() {
        double total = 0;
        for (int i = 1; i < points.size(); i++) {
            total += points.get(i - 1).distanceTo(points.get(i));
        }
        return total;
    }
}
