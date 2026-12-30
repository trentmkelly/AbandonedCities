package io.github.trentmkelly.abandonedcities.planner;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.PriorityQueue;

/**
 * Finds a road between two points that a builder might really have chosen: around hills, along valleys, and
 * across water or through a mountain only when going around would cost more.
 */
final class RouteFinder {

    private static final int STEP = 48;
    /** Sixteen headings, in order around the compass. */
    private static final int[][] HEADINGS = {{1, 0}, {2, 1}, {1, 1}, {1, 2}, {0, 1}, {-1, 2}, {-1, 1}, {-2, 1},
            {-1, 0}, {-2, -1}, {-1, -1}, {-1, -2}, {0, -1}, {1, -2}, {1, -1}, {2, -1}};
    /** Distance covered by one step along each heading. */
    private static final double[] LENGTHS = Arrays.stream(HEADINGS)
            .mapToDouble(h -> Math.sqrt(h[0] * h[0] + h[1] * h[1]) * STEP).toArray();
    /** Grade that is still comfortable to build on. */
    private static final double EASY_GRADE = 0.07;
    /** However steep the land, this is what a block of tunnel or viaduct costs. */
    private static final double ENGINEERING_COST = 5;
    private static final double WATER_COST = 4;
    private static final double TURN_COST = 26;
    private static final int LONGEST_BRIDGE = 900;

    private static final int SPACING = 16;
    private static final int BRIDGE_CLEARANCE = 6;

    private final Terrain terrain;
    /** Fields, woods and forgotten property lines: small reasons not to go perfectly straight. */
    private final Noise obstacles;

    RouteFinder(long seed, Terrain terrain) {
        this.terrain = terrain;
        this.obstacles = new Noise(seed ^ 0x6f62737461636c65L);
    }

    /** Returns null if there is no sensible way across. */
    Road find(int fromX, int fromZ, int toX, int toZ) {
        int margin = (int) (Math.hypot((double) toX - fromX, (double) toZ - fromZ) * 0.3) + 400;
        int minX = Math.min(fromX, toX) - margin;
        int minZ = Math.min(fromZ, toZ) - margin;
        int width = (Math.max(fromX, toX) + margin - minX) / STEP + 1;
        int depth = (Math.max(fromZ, toZ) + margin - minZ) / STEP + 1;

        float[] heights = new float[width * depth];
        Arrays.fill(heights, Float.NaN);
        int start = (fromX - minX) / STEP + (fromZ - minZ) / STEP * width;
        int goal = (toX - minX) / STEP + (toZ - minZ) / STEP * width;

        // The state includes the heading, so that turning can have a price
        double[] costs = new double[width * depth * 16];
        int[] previous = new int[costs.length];
        Arrays.fill(costs, Double.POSITIVE_INFINITY);
        Arrays.fill(previous, -1);
        PriorityQueue<Node> open = new PriorityQueue<>();
        for (int h = 0; h < 16; h++) {
            costs[start * 16 + h] = 0;
            open.add(new Node(start * 16 + h, 0, 0));
        }

        int end = -1;
        while (!open.isEmpty()) {
            Node node = open.poll();
            if (node.cost > costs[node.state]) {
                continue;
            }
            int cell = node.state / 16;
            if (cell == goal) {
                end = node.state;
                break;
            }
            int heading = node.state % 16;
            int cx = cell % width;
            int cz = cell / width;
            for (int turn = -2; turn <= 2; turn++) {
                int next = (heading + turn + 16) % 16;
                int nx = cx + HEADINGS[next][0];
                int nz = cz + HEADINGS[next][1];
                if (nx < 0 || nz < 0 || nx >= width || nz >= depth) {
                    continue;
                }
                double length = LENGTHS[next];
                double from = height(heights, width, minX, minZ, cx, cz);
                double to = height(heights, width, minX, minZ, nx, nz);
                double cost = node.cost + length * costPerBlock(from, to, length)
                        * (1 + 0.45 * Math.abs(obstacles.sample((minX + nx * STEP) / 420.0, (minZ + nz * STEP) / 420.0))) + turn * turn * TURN_COST;
                int state = (nx + nz * width) * 16 + next;
                if (cost < costs[state]) {
                    costs[state] = cost;
                    previous[state] = node.state;
                    double dx = nx - goal % width;
                    double dz = nz - goal / width;
                    double remaining = Math.sqrt(dx * dx + dz * dz) * STEP;
                    open.add(new Node(state, cost, cost + remaining));
                }
            }
        }
        if (end < 0) {
            return null;
        }

        List<double[]> path = new ArrayList<>();
        path.add(new double[]{toX, toZ});
        for (int state = previous[end]; state >= 0 && state / 16 != start; state = previous[state]) {
            int cell = state / 16;
            path.add(new double[]{minX + (cell % width) * (double) STEP, minZ + (cell / width) * (double) STEP});
        }
        path.add(new double[]{fromX, fromZ});
        return build(resample(smooth(smooth(path.reversed()))));
    }

    /**
     * A short road that leaves in a given direction and bends towards its end.
     *
     * @param dirX  the direction, one step long
     */
    Road lane(int fromX, int fromZ, int dirX, int dirZ, int toX, int toZ) {
        double straight = Math.min(28, Math.hypot((double) toX - fromX, (double) toZ - fromZ) / 3);
        List<double[]> path = List.of(new double[]{fromX, fromZ}, new double[]{fromX + dirX * straight, fromZ + dirZ * straight}, new double[]{toX, toZ});
        return build(resample(smooth(smooth(path))));
    }

    private double costPerBlock(double from, double to, double length) {
        int sea = terrain.seaLevel();
        if (from < sea || to < sea) {
            return WATER_COST;
        }
        double steepness = Math.abs(to - from) / length / EASY_GRADE;
        return Math.min(ENGINEERING_COST, 1 + steepness * steepness);
    }

    private float height(float[] heights, int width, int minX, int minZ, int cx, int cz) {
        int i = cx + cz * width;
        if (Float.isNaN(heights[i])) {
            heights[i] = (float) terrain.height(minX + cx * STEP, minZ + cz * STEP);
        }
        return heights[i];
    }

    /** One round of corner cutting. */
    private static List<double[]> smooth(List<double[]> path) {
        List<double[]> result = new ArrayList<>();
        result.add(path.getFirst());
        for (int i = 0; i < path.size() - 1; i++) {
            double[] a = path.get(i);
            double[] b = path.get(i + 1);
            result.add(new double[]{a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25});
            result.add(new double[]{a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75});
        }
        result.add(path.getLast());
        return result;
    }

    private static List<double[]> resample(List<double[]> path) {
        List<double[]> result = new ArrayList<>();
        result.add(path.getFirst());
        double untilNext = SPACING;
        for (int i = 0; i < path.size() - 1; i++) {
            double[] a = path.get(i);
            double[] b = path.get(i + 1);
            double length = Math.hypot(b[0] - a[0], b[1] - a[1]);
            double at = untilNext;
            for (; at < length; at += SPACING) {
                double t = at / length;
                result.add(new double[]{a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t});
            }
            untilNext = at - length;
        }
        result.add(path.getLast());
        return result;
    }

    /** Gives the path a height and decides where it needs bridges, viaducts and tunnels. */
    private Road build(List<double[]> path) {
        int n = path.size();
        int sea = terrain.seaLevel();
        double[] ground = new double[n];
        boolean[] water = new boolean[n];
        double waterRun = 0;
        for (int i = 0; i < n; i++) {
            double h = terrain.height((int) Math.round(path.get(i)[0]), (int) Math.round(path.get(i)[1]));
            water[i] = h < sea;
            ground[i] = water[i] ? sea + BRIDGE_CLEARANCE : h;
            waterRun = water[i] ? waterRun + SPACING : 0;
            if (waterRun > LONGEST_BRIDGE) {
                return null;
            }
        }

        // The highest and lowest profiles that respect the grade limit; halfway between them does too
        double[] upper = ground.clone();
        double[] lower = ground.clone();
        double rise = Road.MAX_GRADE * SPACING;
        for (int i = 1; i < n; i++) {
            upper[i] = Math.max(upper[i], upper[i - 1] - rise);
            lower[i] = Math.min(lower[i], lower[i - 1] + rise);
        }
        for (int i = n - 2; i >= 0; i--) {
            upper[i] = Math.max(upper[i], upper[i + 1] - rise);
            lower[i] = Math.min(lower[i], lower[i + 1] + rise);
        }

        List<Road.Point> points = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            double y = (upper[i] + lower[i]) / 2;
            Road.Kind kind = water[i] ? Road.Kind.BRIDGE
                    : y - ground[i] > 7 ? Road.Kind.VIADUCT
                    : ground[i] - y > 9 ? Road.Kind.TUNNEL : Road.Kind.GROUND;
            if (water[i]) {
                y = Math.max(y, sea + 3);
            }
            points.add(new Road.Point((int) Math.round(path.get(i)[0]), (int) Math.round(path.get(i)[1]), y, kind));
        }
        return new Road(points);
    }

    private record Node(int state, double cost, double estimate) implements Comparable<Node> {
        @Override
        public int compareTo(Node other) {
            int byEstimate = Double.compare(estimate, other.estimate);
            return byEstimate != 0 ? byEstimate : Integer.compare(state, other.state);
        }
    }
}
