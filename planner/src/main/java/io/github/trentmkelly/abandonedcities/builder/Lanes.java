package io.github.trentmkelly.abandonedcities.builder;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.PriorityQueue;
import java.util.function.IntPredicate;

/** The streets of a city in the End. They follow the land, keep away from the edges, and join streets that are already there. */
final class Lanes {

    /** What a column is used for. */
    enum Use {
        FREE, KERB, PATH, STREET, SQUARE,
        /** Below or right beside a bridge. */
        BRIDGE,
        /** Where people walk across a bridge. */
        CROSSING, LOT
    }

    /** Paths are looked for on every second column. */
    private static final int GRID = 2;
    private static final int[][] MOVES = {{1, 0}, {0, 1}, {-1, 0}, {0, -1}, {1, 1}, {1, -1}, {-1, 1}, {-1, -1}};
    private static final int CLEAR = 2;

    /** A finished street as the points along its middle. */
    record Lane(List<double[]> points, double half) {
    }

    private record Step(int at, double cost) {
    }

    private final IslandMap land;
    final Use[] use;
    /** Height of the feet of whoever walks here, in halves. */
    final short[] feet;
    final List<Lane> lanes = new ArrayList<>();

    Lanes(IslandMap land) {
        this.land = land;
        this.use = new Use[land.size * land.size];
        this.feet = new short[use.length];
        Arrays.fill(use, Use.FREE);
    }

    Use at(int x, int z) {
        return land.contains(x, z) ? use[land.index(x, z)] : Use.LOT;
    }

    int feet(int x, int z) {
        return land.contains(x, z) ? feet[land.index(x, z)] : 0;
    }

    boolean isWalkable(int x, int z) {
        Use here = at(x, z);
        return here == Use.STREET || here == Use.PATH || here == Use.SQUARE;
    }

    void mark(int x, int z, Use as, int height) {
        if (land.contains(x, z)) {
            use[land.index(x, z)] = as;
            feet[land.index(x, z)] = (short) height;
        }
    }

    /**
     * Leads a street from here to the closest one there is, and draws it.
     *
     * @param height  of its beginning, in halves
     * @param longest  how far it may go
     * @return false if there is no way, and nothing was changed
     */
    boolean join(int x, int z, int height, double half, double longest) {
        return draw(find(x, z, longest, at -> isWalkable(land.minX + at % land.size, land.minZ + at / land.size)), height, half);
    }

    /** The cheapest way from a column to one that fits, as columns on the way, or null. */
    private List<int[]> find(int fromX, int fromZ, double longest, IntPredicate goal) {
        int width = land.size / GRID;
        double[] cost = new double[width * width];
        int[] back = new int[width * width];
        Arrays.fill(cost, Double.MAX_VALUE);
        PriorityQueue<Step> open = new PriorityQueue<>((a, b) -> a.cost != b.cost ? Double.compare(a.cost, b.cost) : Integer.compare(a.at, b.at));
        int start = Math.floorDiv(fromX - land.minX, GRID) + Math.floorDiv(fromZ - land.minZ, GRID) * width;
        cost[start] = 0;
        back[start] = -1;
        open.add(new Step(start, 0));
        while (!open.isEmpty()) {
            Step next = open.poll();
            if (next.cost > cost[next.at]) {
                continue;
            }
            int x = next.at % width * GRID;
            int z = next.at / width * GRID;
            if (goal.test(x + z * land.size)) {
                List<int[]> way = new ArrayList<>();
                for (int at = next.at; at >= 0; at = back[at]) {
                    way.add(new int[]{land.minX + at % width * GRID, land.minZ + at / width * GRID});
                }
                Collections.reverse(way);
                way.set(0, new int[]{fromX, fromZ});
                return way;
            }
            if (next.cost > longest * 2.5) {
                return null;
            }
            for (int[] move : MOVES) {
                int nx = next.at % width + move[0];
                int nz = next.at / width + move[1];
                if (nx < 1 || nz < 1 || nx >= width - 1 || nz >= width - 1) {
                    continue;
                }
                int worldX = land.minX + nx * GRID;
                int worldZ = land.minZ + nz * GRID;
                int top = land.top(worldX, worldZ);
                if (top == 0 || isBlocked(worldX, worldZ, fromX, fromZ)) {
                    continue;
                }
                double inland = land.inland(worldX, worldZ);
                double steep = Math.abs(top - land.top(land.minX + x, land.minZ + z));
                double step = Math.hypot(move[0], move[1]) * GRID * (isWalkable(worldX, worldZ) ? 0.5 : 1 + (inland < 3 ? 9 : inland < 7 ? 1.5 : 0)) + steep * 1.6;
                int to = nx + nz * width;
                if (next.cost + step < cost[to]) {
                    cost[to] = next.cost + step;
                    back[to] = next.at;
                    open.add(new Step(to, cost[to]));
                }
            }
        }
        return null;
    }

    /** Streets keep some distance from houses, except right in front of the one they lead to. */
    private boolean isBlocked(int x, int z, int fromX, int fromZ) {
        boolean near = Math.max(Math.abs(x - fromX), Math.abs(z - fromZ)) <= 4;
        for (int dx = -CLEAR; dx <= CLEAR; dx += CLEAR) {
            for (int dz = -CLEAR; dz <= CLEAR; dz += CLEAR) {
                Use here = at(x + dx, z + dz);
                if ((here == Use.LOT || here == Use.BRIDGE || here == Use.CROSSING) && (!near || dx == 0 && dz == 0)) {
                    return true;
                }
            }
        }
        return false;
    }

    private boolean draw(List<int[]> way, int height, double half) {
        if (way == null) {
            return false;
        }
        int[] last = way.getLast();
        int goal = feet(last[0], last[1]);
        List<double[]> points = new ArrayList<>();
        way.forEach(at -> points.add(new double[]{at[0] + 0.5, at[1] + 0.5}));
        List<double[]> smooth = points;
        for (int round = 0; round < 3 && smooth.size() > 2; round++) {
            List<double[]> finer = new ArrayList<>(List.of(smooth.getFirst()));
            for (int i = 1; i < smooth.size(); i++) {
                double[] a = smooth.get(i - 1);
                double[] b = smooth.get(i);
                finer.add(new double[]{a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25});
                finer.add(new double[]{a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75});
            }
            finer.add(smooth.getLast());
            smooth = finer;
        }
        int[] levels = level(smooth, height, goal);
        lanes.add(new Lane(smooth, half));
        double wide = half + 1;
        // The closest point decides the height of each column
        int minX = (int) Math.floor(smooth.stream().mapToDouble(p -> p[0]).min().orElseThrow() - wide) - 1;
        int minZ = (int) Math.floor(smooth.stream().mapToDouble(p -> p[1]).min().orElseThrow() - wide) - 1;
        int maxX = (int) Math.ceil(smooth.stream().mapToDouble(p -> p[0]).max().orElseThrow() + wide) + 1;
        int maxZ = (int) Math.ceil(smooth.stream().mapToDouble(p -> p[1]).max().orElseThrow() + wide) + 1;
        int columns = maxX - minX + 1;
        double[] best = new double[columns * (maxZ - minZ + 1)];
        int[] nearest = new int[best.length];
        Arrays.fill(best, 99);
        int reach = (int) Math.ceil(wide) + 1;
        for (int i = 0; i < smooth.size(); i++) {
            double[] p = smooth.get(i);
            for (int x = (int) Math.floor(p[0]) - reach; x <= p[0] + reach; x++) {
                for (int z = (int) Math.floor(p[1]) - reach; z <= p[1] + reach; z++) {
                    if (x < minX || z < minZ || x > maxX || z > maxZ) {
                        continue;
                    }
                    double distance = Math.hypot(x + 0.5 - p[0], z + 0.5 - p[1]);
                    int at = x - minX + (z - minZ) * columns;
                    if (distance < best[at]) {
                        best[at] = distance;
                        nearest[at] = i;
                    }
                }
            }
        }
        for (int at = 0; at < best.length; at++) {
            int x = minX + at % columns;
            int z = minZ + at / columns;
            Use here = at(x, z);
            if (best[at] <= half && (here == Use.FREE || here == Use.KERB)) {
                mark(x, z, half > 2 ? Use.STREET : Use.PATH, levels[nearest[at]]);
            } else if (best[at] <= wide && here == Use.FREE) {
                mark(x, z, Use.KERB, levels[nearest[at]]);
            }
        }
        return true;
    }

    /** Heights along a street, in halves: as close to the land as slopes allow that nobody has to jump. */
    private int[] level(List<double[]> points, int from, int to) {
        int count = points.size();
        double[] along = new double[count];
        double[] wish = new double[count];
        for (int i = 0; i < count; i++) {
            double[] p = points.get(i);
            along[i] = i == 0 ? 0 : along[i - 1] + Math.hypot(p[0] - points.get(i - 1)[0], p[1] - points.get(i - 1)[1]);
            double top = land.smooth((int) Math.floor(p[0]), (int) Math.floor(p[1]), 3);
            wish[i] = top == 0 ? from : top * 2;
        }
        double length = Math.max(1, along[count - 1]);
        double slope = Math.max(0.8, Math.abs(to - from) / length);
        double[] low = new double[count];
        double[] high = new double[count];
        for (int i = 0; i < count; i++) {
            double least = Math.max(from - along[i] * slope, to - (length - along[i]) * slope);
            double most = Math.min(from + along[i] * slope, to + (length - along[i]) * slope);
            wish[i] = Math.clamp(wish[i], Math.min(least, most), Math.max(least, most));
            low[i] = wish[i];
            high[i] = wish[i];
        }
        for (int i = 1; i < count; i++) {
            low[i] = Math.min(low[i], low[i - 1] + (along[i] - along[i - 1]) * slope);
            high[i] = Math.max(high[i], high[i - 1] - (along[i] - along[i - 1]) * slope);
        }
        for (int i = count - 2; i >= 0; i--) {
            low[i] = Math.min(low[i], low[i + 1] + (along[i + 1] - along[i]) * slope);
            high[i] = Math.max(high[i], high[i + 1] - (along[i + 1] - along[i]) * slope);
        }
        int[] result = new int[count];
        for (int i = 0; i < count; i++) {
            result[i] = (int) Math.round((low[i] + high[i]) / 2);
        }
        return result;
    }
}
