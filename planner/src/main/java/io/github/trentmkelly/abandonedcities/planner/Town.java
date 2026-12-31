package io.github.trentmkelly.abandonedcities.planner;

/**
 * A small settlement between the cities, planned and built like a tiny city.
 *
 * @param place   the town itself. Its purpose is its trade; materials and usually its end are those of the closest city.
 * @param near    the closest city, or null if there is none for a long way
 * @param access  how it is reached
 */
public record Town(City place, City near, Access access) {

    /**
     * The main street runs square to the world, and its road leaves from one end.
     *
     * @param dirX     the direction from the middle of the town to that end, one step long
     * @param dirZ     the same
     * @param gate     distance from the middle to that end, in blocks
     * @param highway  what the road joins, or null if no road comes here
     * @param point    which point of the highway
     */
    public record Access(int dirX, int dirZ, int gate, Highway highway, int point) {
    }

    static final String INHABITED = "inhabited";

    /** Furthest that fields reach from the middle, as a multiple of the radius. */
    static final double REACH = 1.9;

    public int x() {
        return place.x();
    }

    public int z() {
        return place.z();
    }

    public int radius() {
        return place.radius();
    }

    public String name() {
        return place.name();
    }

    public int gateX() {
        return x() + access.dirX * access.gate;
    }

    public int gateZ() {
        return z() + access.dirZ * access.gate;
    }

    /** True for the few that made it. */
    public boolean isInhabited() {
        return place.identity().has(INHABITED);
    }

    /** How far from the middle anything of the town can be, in blocks. */
    public int reach() {
        return (int) (radius() * REACH) + 48;
    }
}
