package io.github.trentmkelly.abandonedcities.planner;

import java.util.List;

/** The rough layout of a city, on a grid of 16-block cells: how far it reaches, its districts and landmarks. */
public final class CityPlan {

    public static final int CELL = 16;
    /** How far the plan extends from the centre, as a percentage of the city's radius. */
    public static final int REACH_PERCENT = 150;

    public enum District { NONE, OLD_CORE, DOWNTOWN, INNER, INDUSTRIAL, SUBURB }

    public record Landmark(LandmarkType type, int x, int z) {
    }

    private final City city;
    private final int minX;
    private final int minZ;
    private final int size;
    private final District[] districts;
    private final float[] density;
    private final List<Landmark> landmarks;

    CityPlan(City city, int minX, int minZ, int size, District[] districts, float[] density, List<Landmark> landmarks) {
        this.city = city;
        this.minX = minX;
        this.minZ = minZ;
        this.size = size;
        this.districts = districts;
        this.density = density;
        this.landmarks = List.copyOf(landmarks);
    }

    public City city() {
        return city;
    }

    public List<Landmark> landmarks() {
        return landmarks;
    }

    public District districtAt(int x, int z) {
        int i = index(x, z);
        return i < 0 ? District.NONE : districts[i];
    }

    /** From 0 at the edge of town to 1 among the tallest towers. */
    public float densityAt(int x, int z) {
        int i = index(x, z);
        return i < 0 ? 0 : density[i];
    }

    private int index(int x, int z) {
        int cx = Math.floorDiv(x - minX, CELL);
        int cz = Math.floorDiv(z - minZ, CELL);
        return cx < 0 || cz < 0 || cx >= size || cz >= size ? -1 : cx + cz * size;
    }
}
