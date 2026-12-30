package io.github.trentmkelly.abandonedcities.planner;

/**
 * A major city: where it is and who it was, but not yet how it is laid out.
 *
 * @param isTown  true for a {@link Town}, which is planned in its own way but built like any city
 */
public record City(int cellX, int cellZ, int x, int z, int radius, SiteSurvey site, Identity identity, boolean isTown) {

    public String name() {
        return identity.name();
    }

    double distanceTo(City other) {
        return Math.hypot((double) x - other.x, (double) z - other.z);
    }

    /** A stable order that does not depend on which city was found first. */
    static int compare(City a, City b) {
        return a.cellX != b.cellX ? Integer.compare(a.cellX, b.cellX) : Integer.compare(a.cellZ, b.cellZ);
    }
}
