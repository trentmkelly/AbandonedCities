package io.github.trentmkelly.abandonedcities.planner;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Deque;
import java.util.List;

/** Looks for a large island in the End with many others around it, close enough for bridges. */
final class BrokenPlanner {

    /** Distance between the places looked at, in blocks. */
    private static final int STEP = 32;
    /** No more than this much of a cell is searched, in steps along each side. */
    private static final int MOST = 176;
    /** Blocks that stay free along the edge of each cell, so that two cities never meet. */
    private static final int MARGIN = BrokenCity.REACH + 64;
    /** From the middle of the world. Closer in there is only the central island, and the gateways around it. */
    private static final int LEAST = 1500;
    private static final int AROUND = 9;
    private static final int TRIES = 90;
    /** Least distance from the middle of the city to the edge of its island, in steps. */
    private static final double ROOM = 2.2;
    /** How much of the area would be land in the best of all places. */
    private static final double IDEAL = 0.42;
    private static final int[][] SIDES = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    private record Spot(int x, int z, double room, double score) {
    }

    private final long seed;
    private final Islands land;
    private final int spacing;

    BrokenPlanner(long seed, Islands land, int spacing) {
        this.seed = seed;
        this.land = land;
        this.spacing = spacing;
    }

    /** Null if no part of this cell has the right islands. */
    BrokenCity find(int cellX, int cellZ) {
        Rand rand = Rand.at(seed, "broken", cellX, cellZ);
        int free = Math.floorDiv(spacing - MARGIN * 2, STEP);
        int count = Math.min(MOST, free);
        int fromX = cellX * spacing + MARGIN + rand.nextInt(free - count + 1) * STEP;
        int fromZ = cellZ * spacing + MARGIN + rand.nextInt(free - count + 1) * STEP;
        int size = count + AROUND * 2;
        boolean[] solid = new boolean[size * size];
        for (int i = 0; i < solid.length; i++) {
            solid[i] = land.mass(fromX + (i % size - AROUND) * STEP, fromZ + (i / size - AROUND) * STEP) > Islands.SHORE + 0.05;
        }
        List<Spot> spots = new ArrayList<>();
        for (int i = AROUND; i < size - AROUND; i++) {
            for (int k = AROUND; k < size - AROUND; k++) {
                int x = fromX + (i - AROUND) * STEP;
                int z = fromZ + (k - AROUND) * STEP;
                if (solid[i + k * size] && Math.hypot(x, z) > LEAST) {
                    double room = room(solid, size, i, k);
                    if (room >= ROOM) {
                        spots.add(new Spot(i, k, room, room + Rand.roll(seed, x, 3, z) * 0.6));
                    }
                }
            }
        }
        spots.sort(Comparator.comparingDouble(Spot::score).reversed().thenComparingInt(Spot::x).thenComparingInt(Spot::z));
        Spot best = null;
        for (Spot spot : spots.subList(0, Math.min(TRIES, spots.size()))) {
            double score = score(solid, size, spot);
            if (best == null || score > best.score) {
                best = new Spot(spot.x, spot.z, spot.room, score);
            }
        }
        if (best == null || best.score < 0) {
            return null;
        }
        int x = fromX + (best.x - AROUND) * STEP;
        int z = fromZ + (best.z - AROUND) * STEP;
        return new BrokenCity(x, z, Rand.at(seed, "broken_luck", x, z).nextLong());
    }

    /** Distance to the closest void, in steps. */
    private static double room(boolean[] solid, int size, int x, int z) {
        double least = 4;
        for (int dx = -4; dx <= 4; dx++) {
            for (int dz = -4; dz <= 4; dz++) {
                if (!solid[x + dx + (z + dz) * size]) {
                    least = Math.min(least, Math.hypot(dx, dz));
                }
            }
        }
        return least;
    }

    /** Better with more islands around, and with neither too much land nor too little. Below 0 it will not do at all. */
    private static double score(boolean[] solid, int size, Spot spot) {
        boolean[] seen = new boolean[solid.length];
        int islands = 0;
        int land = 0;
        int all = 0;
        for (int dx = -AROUND; dx <= AROUND; dx++) {
            for (int dz = -AROUND; dz <= AROUND; dz++) {
                all++;
                int at = spot.x + dx + (spot.z + dz) * size;
                if (!solid[at] || seen[at]) {
                    continue;
                }
                int area = 0;
                Deque<Integer> open = new ArrayDeque<>(List.of(at));
                seen[at] = true;
                while (!open.isEmpty()) {
                    int next = open.pop();
                    area++;
                    for (int[] side : SIDES) {
                        int x = next % size + side[0];
                        int z = next / size + side[1];
                        if (Math.abs(x - spot.x) <= AROUND && Math.abs(z - spot.z) <= AROUND && solid[x + z * size] && !seen[x + z * size]) {
                            seen[x + z * size] = true;
                            open.push(x + z * size);
                        }
                    }
                }
                land += area;
                islands += area > 1 ? 1 : 0;
            }
        }
        double share = land / (double) all;
        return islands < 4 || share < 0.2 ? -1 : Math.min(islands, 9) * 0.35 + spot.room * 0.8 - Math.abs(share - IDEAL) * 6 + 1;
    }
}
