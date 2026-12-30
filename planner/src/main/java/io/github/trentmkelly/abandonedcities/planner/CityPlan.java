package io.github.trentmkelly.abandonedcities.planner;

import java.util.List;

/** The rough layout of a city, on a grid of 16-block cells: how far it reaches, its districts and landmarks. */
public final class CityPlan {

    public static final int CELL = 16;
    /** How far the plan extends from the centre, as a percentage of the city's radius. */
    public static final int REACH_PERCENT = 150;

    /** Widest river a main road crosses on its own, in highway points. */
    private static final int LONGEST_CROSSING = 10;

    /** The last two only exist in towns. */
    public enum District { NONE, OLD_CORE, DOWNTOWN, INNER, INDUSTRIAL, SUBURB, MAIN_STREET, FARMLAND }

    public record Landmark(LandmarkType type, int x, int z) {
    }

    private final City city;
    private final int minX;
    private final int minZ;
    private final int size;
    private final District[] districts;
    private final float[] density;
    private final double[] heights;
    private final int seaLevel;
    private final List<Landmark> landmarks;

    CityPlan(City city, int minX, int minZ, int size, District[] districts, float[] density, double[] heights,
             int seaLevel, List<Landmark> landmarks) {
        this.city = city;
        this.minX = minX;
        this.minZ = minZ;
        this.size = size;
        this.districts = districts;
        this.density = density;
        this.heights = heights;
        this.seaLevel = seaLevel;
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

    /** Ground height, interpolated between the cells the plan sampled. */
    public double heightAt(double x, double z) {
        double gx = Math.max(0, Math.min(size - 1.001, (x - minX) / CELL - 0.5));
        double gz = Math.max(0, Math.min(size - 1.001, (z - minZ) / CELL - 0.5));
        int cx = (int) gx;
        int cz = (int) gz;
        double tx = gx - cx;
        double tz = gz - cz;
        double north = heights[cx + cz * size] * (1 - tx) + heights[cx + 1 + cz * size] * tx;
        double south = heights[cx + (cz + 1) * size] * (1 - tx) + heights[cx + 1 + (cz + 1) * size] * tx;
        return north * (1 - tz) + south * tz;
    }

    public boolean isWater(double x, double z) {
        return heightAt(x, z) < seaLevel;
    }

    public int seaLevel() {
        return seaLevel;
    }

    public int minX() {
        return minX;
    }

    public int minZ() {
        return minZ;
    }

    /** Width of the planned square, in blocks. */
    public int width() {
        return size * CELL;
    }

    public boolean contains(double x, double z) {
        return districtAt((int) Math.floor(x), (int) Math.floor(z)) != District.NONE;
    }

    /**
     * How many of a highway's points the city's own main road covers, counting from the centre outwards. It crosses
     * a river if the far bank is part of the city and about as high; beyond that the highway takes over.
     */
    public int pointsInside(List<Road.Point> outward) {
        int inside = 0;
        for (int i = 0; i < outward.size(); i++) {
            Road.Point point = outward.get(i);
            boolean central = Math.hypot(point.x() - city.x(), point.z() - city.z()) <= city.radius() * 0.3;
            if (central || contains(point.x(), point.z())) {
                Road.Point last = outward.get(Math.max(0, inside - 1));
                double drop = Math.abs(heightAt(point.x(), point.z()) - heightAt(last.x(), last.z()));
                if (!central && i > inside && drop > 4 + Road.distance(point, last) * Road.MAX_GRADE) {
                    break;
                }
                inside = i + 1;
            } else if (!isWater(point.x(), point.z()) || i - inside > LONGEST_CROSSING) {
                break;
            }
        }
        return inside;
    }

    private int index(int x, int z) {
        int cx = Math.floorDiv(x - minX, CELL);
        int cz = Math.floorDiv(z - minZ, CELL);
        return cx < 0 || cz < 0 || cx >= size || cz >= size ? -1 : cx + cz * size;
    }
}
