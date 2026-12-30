package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Street.Vec;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.PriorityQueue;
import java.util.Set;
import java.util.function.IntPredicate;
import java.util.function.ToIntBiFunction;

/**
 * Lays one unbroken loop of rails through a tunnel: out along one side, around the end, and back along the other. A
 * minecart can go round forever.
 */
final class Rails {

    enum Type { PLAIN, POWERED }

    /** @param shape  which way it runs, as the game names it */
    record Rail(int x, int y, int z, String shape, Type type) {

        String block(boolean waterlogged) {
            return (type == Type.POWERED ? "powered_rail[powered=true,shape=" : "rail[shape=") + shape + (waterlogged ? ",waterlogged=true]" : "]");
        }
    }

    private record Cell(int x, int z) {

        Cell step(int side, int distance) {
            return new Cell(x + SIDES[side][0] * distance, z + SIDES[side][1] * distance);
        }
    }

    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    private static final String[] NAMES = {"north", "east", "south", "west"};
    /** Distance of each track from the middle of the tunnel. */
    private static final int OFFSET = 2;
    /** How often a cart gets a push. Measured in the game: under water it stalls with 8, and keeps going with 4. */
    private static final int POWER_SPACING = 8;
    private static final int WET_POWER_SPACING = 3;

    private Rails() {
    }

    /**
     * @param level  height for the rails at each position; must be flat near both ends
     * @param wet    whether rails at a height are under water
     */
    static List<Rail> loop(List<Vec> track, ToIntBiFunction<Integer, Integer> level, IntPredicate wet) {
        Vec first = track.getFirst();
        Vec last = track.getLast();
        int out = side(last.x() - track.get(track.size() - 2).x(), last.z() - track.get(track.size() - 2).z());
        int back = side(first.x() - track.get(1).x(), first.z() - track.get(1).z());
        Cell end = new Cell((int) Math.floor(last.x()), (int) Math.floor(last.z()));
        Cell start = new Cell((int) Math.floor(first.x()), (int) Math.floor(first.z()));

        Set<Cell> taken = new HashSet<>();
        List<Cell> path = new ArrayList<>(route(offset(track, OFFSET), start.step(left(back), OFFSET), (back + 2) % 4,
                end.step(right(out), OFFSET), out, taken));
        taken.addAll(path);
        turnAround(path, out);
        path.addAll(route(offset(track.reversed(), OFFSET), end.step(left(out), OFFSET), (out + 2) % 4,
                start.step(right(back), OFFSET), back, taken));
        turnAround(path, back);
        return shape(path, level, wet);
    }

    private static int side(double dx, double dz) {
        return Math.abs(dx) > Math.abs(dz) ? dx > 0 ? 1 : 3 : dz > 0 ? 2 : 0;
    }

    private static int right(int side) {
        return (side + 1) % 4;
    }

    private static int left(int side) {
        return (side + 3) % 4;
    }

    /** The tight bend at a terminus, from the last cell of one track to just before the first cell of the other. */
    private static void turnAround(List<Cell> path, int heading) {
        Cell from = path.getLast();
        path.add(from.step(heading, 1));
        for (int i = 0; i <= OFFSET * 2; i++) {
            path.add(from.step(heading, 2).step(left(heading), i));
        }
        path.add(from.step(heading, 1).step(left(heading), OFFSET * 2));
    }

    /** The line moved to its right. */
    private static List<Vec> offset(List<Vec> line, double distance) {
        List<Vec> moved = new ArrayList<>();
        for (int i = 0; i < line.size(); i++) {
            Vec a = line.get(Math.max(0, i - 1));
            Vec b = line.get(Math.min(line.size() - 1, i + 1));
            double length = Math.max(1e-6, Math.hypot(b.x() - a.x(), b.z() - a.z()));
            moved.add(new Vec(line.get(i).x() - (b.z() - a.z()) / length * distance, line.get(i).z() + (b.x() - a.x()) / length * distance));
        }
        return moved;
    }

    private record Node(int state, double cost) implements Comparable<Node> {
        @Override
        public int compareTo(Node other) {
            int byCost = Double.compare(cost, other.cost);
            return byCost != 0 ? byCost : Integer.compare(state, other.state);
        }
    }

    /**
     * The cells that follow a line most closely, from one end to the other. Bends are always two blocks apart or more,
     * because only straight rails can climb or carry power.
     */
    private static List<Cell> route(List<Vec> line, Cell from, int heading, Cell to, int arriving, Set<Cell> taken) {
        Lines<Vec> lines = new Lines<>(4);
        int minX = Math.min(from.x, to.x);
        int minZ = Math.min(from.z, to.z);
        int maxX = Math.max(from.x, to.x);
        int maxZ = Math.max(from.z, to.z);
        for (int i = 1; i < line.size(); i++) {
            Vec a = line.get(i - 1);
            Vec b = line.get(i);
            lines.add(new Lines.Segment<>(a, i, a.x(), a.z(), b.x(), b.z(), 0));
            minX = Math.min(minX, (int) Math.floor(Math.min(a.x(), b.x())));
            minZ = Math.min(minZ, (int) Math.floor(Math.min(a.z(), b.z())));
            maxX = Math.max(maxX, (int) Math.ceil(Math.max(a.x(), b.x())));
            maxZ = Math.max(maxZ, (int) Math.ceil(Math.max(a.z(), b.z())));
        }
        minX -= 5;
        minZ -= 5;
        int width = maxX + 6 - minX;
        int depth = maxZ + 6 - minZ;

        // One state per cell, heading, and whether the last rail was a bend
        float[] distances = new float[width * depth];
        Arrays.fill(distances, Float.NaN);
        double[] costs = new double[width * depth * 8];
        int[] previous = new int[costs.length];
        Arrays.fill(costs, Double.POSITIVE_INFINITY);
        int start = (from.x - minX + (from.z - minZ) * width) * 8 + heading * 2;
        int goal = (to.x - minX + (to.z - minZ) * width) * 8 + arriving * 2;
        PriorityQueue<Node> open = new PriorityQueue<>();
        costs[start] = 0;
        previous[start] = -1;
        open.add(new Node(start, 0));
        while (!open.isEmpty()) {
            Node node = open.poll();
            if (node.cost > costs[node.state]) {
                continue;
            }
            if (node.state == goal) {
                List<Cell> path = new ArrayList<>();
                for (int state = goal; state >= 0; state = previous[state]) {
                    path.add(new Cell(minX + state / 8 % width, minZ + state / 8 / width));
                }
                return path.reversed();
            }
            int cx = node.state / 8 % width;
            int cz = node.state / 8 / width;
            int facing = node.state / 2 % 4;
            boolean bent = node.state % 2 == 1;
            // Leaving this cell in a new direction makes this cell the bend
            for (int turn = bent ? 0 : -1; turn <= (bent ? 0 : 1); turn++) {
                int next = (facing + turn + 4) % 4;
                int nx = cx + SIDES[next][0];
                int nz = cz + SIDES[next][1];
                if (nx < 0 || nz < 0 || nx >= width || nz >= depth || node.state == start && turn != 0) {
                    continue;
                }
                int cell = nx + nz * width;
                if (Float.isNaN(distances[cell])) {
                    Lines.Hit<Vec> hit = lines.nearest(minX + nx + 0.5, minZ + nz + 0.5);
                    distances[cell] = hit == null || taken.contains(new Cell(minX + nx, minZ + nz)) ? Float.POSITIVE_INFINITY : (float) Math.abs(hit.across());
                }
                double cost = node.cost + 0.3 + (turn == 0 ? 0 : 0.05) + distances[cell] * distances[cell];
                int state = cell * 8 + next * 2 + (turn == 0 ? 0 : 1);
                if (cost < costs[state]) {
                    costs[state] = cost;
                    previous[state] = node.state;
                    open.add(new Node(state, cost));
                }
            }
        }
        throw new IllegalStateException("No way for the rails from " + from + " to " + to);
    }

    /** Settles heights, bends, slopes and power along a closed loop of cells. */
    private static List<Rail> shape(List<Cell> loop, ToIntBiFunction<Integer, Integer> level, IntPredicate wet) {
        int n = loop.size();
        int[] sides = new int[n];
        for (int i = 0; i < n; i++) {
            Cell a = loop.get(i);
            Cell b = loop.get((i + 1) % n);
            sides[i] = side(b.x - a.x, b.z - a.z);
        }
        int[] y = new int[n];
        int[] climbs = new int[n];
        Arrays.fill(climbs, -1);
        y[0] = level.applyAsInt(loop.getFirst().x, loop.getFirst().z);
        for (int i = 1; i < n; i++) {
            // Slopes belong to the lower of the two rails, and that one has to be straight
            int wanted = level.applyAsInt(loop.get(i).x, loop.get(i).z);
            y[i] = y[i - 1];
            if (wanted > y[i] && i > 1 && sides[i - 2] == sides[i - 1] && climbs[i - 1] < 0) {
                y[i]++;
                climbs[i - 1] = sides[i - 1];
            } else if (wanted < y[i] && sides[i - 1] == sides[i]) {
                y[i]--;
                climbs[i] = (sides[i] + 2) % 4;
            }
        }
        List<Rail> rails = new ArrayList<>(n);
        int sincePower = POWER_SPACING;
        for (int i = 0; i < n; i++) {
            int behind = (sides[(i + n - 1) % n] + 2) % 4;
            int ahead = sides[i];
            boolean straight = (behind + 2) % 4 == ahead;
            int spacing = wet.test(y[i]) ? WET_POWER_SPACING : POWER_SPACING;
            boolean powered = straight && (climbs[i] >= 0 || sincePower >= spacing - 1);
            sincePower = powered ? 0 : sincePower + 1;
            String shape;
            if (climbs[i] >= 0) {
                shape = "ascending_" + NAMES[climbs[i]];
            } else if (straight) {
                shape = ahead % 2 == 0 ? "north_south" : "east_west";
            } else {
                // North or south always comes first
                shape = ahead % 2 == 0 ? NAMES[ahead] + "_" + NAMES[behind] : NAMES[behind] + "_" + NAMES[ahead];
            }
            rails.add(new Rail(loop.get(i).x, y[i], loop.get(i).z, shape, powered ? Type.POWERED : Type.PLAIN));
        }
        return List.copyOf(rails);
    }
}
