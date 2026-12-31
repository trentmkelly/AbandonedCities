package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.BrokenCity;
import io.github.trentmkelly.abandonedcities.planner.Islands;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** The land below a city in the End, exactly as the game is going to make it: where each island begins and ends, on top and below. */
final class IslandMap {

    /** One island. {@code x} and {@code z} are its place furthest from any edge that is well within reach, and {@code room} says how far that is. */
    record Isle(int number, int area, int x, int z, double room) {
    }

    /** Thinner sheets of rock than this along the edges carry nothing. */
    private static final int THIN = 4;
    private static final int LOWEST = 44;
    /** No island has its middle further out than this. */
    private static final int CORE = 262;
    private static final int[][] SIDES = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    final int minX;
    final int minZ;
    /** Width of the map in blocks. */
    final int size;
    final List<Isle> isles = new ArrayList<>();
    /** The first free height above the land, or 0 where there is none worth the name. */
    private final short[] top;
    /** The lowest block of the land. */
    private final short[] under;
    /** Distance to the closest edge, in thirds of a block. */
    private final short[] inland;
    private final short[] isle;
    /** Distance to the closest land where there is none, in thirds of a block. */
    private final short[] offshore;
    private final BrokenCity city;
    private final float[] density;
    private final int corners;

    IslandMap(BrokenCity city, Islands land) {
        this.city = city;
        int step = Islands.STEP;
        minX = Math.floorDiv(city.x() - BrokenCity.REACH, step) * step;
        minZ = Math.floorDiv(city.z() - BrokenCity.REACH, step) * step;
        size = BrokenCity.REACH * 2 + step;
        corners = size / step + 1;
        density = land.density(minX, minZ, corners, corners);
        top = new short[size * size];
        under = new short[size * size];
        inland = new short[size * size];
        isle = new short[size * size];
        offshore = new short[size * size];
        double[] column = new double[Islands.LAYERS];
        for (int z = 0; z < size; z++) {
            for (int x = 0; x < size; x++) {
                measure(x, z, column);
            }
        }
        for (int i = 0; i < inland.length; i++) {
            boolean border = i % size == 0 || i / size == 0 || i % size == size - 1 || i / size == size - 1;
            inland[i] = (short) (top[i] == 0 || border ? 0 : 9999);
            offshore[i] = (short) (top[i] > 0 ? 0 : 9999);
        }
        spread(inland);
        spread(offshore);
        count();
    }

    private void measure(int x, int z, double[] column) {
        blend(x, z, column);
        int high = -1;
        int low = -1;
        for (int y = (Islands.LAYERS - 1) * Islands.RISE - 1; y >= 0; y--) {
            if (solid(column, y)) {
                high = high < 0 ? y : high;
                low = y;
            } else if (high >= 0) {
                break;
            }
        }
        if (high >= LOWEST && high - low >= THIN) {
            top[x + z * size] = (short) (high + 1);
            under[x + z * size] = (short) low;
        }
    }

    /** How solid the land is along one column, at every fourth block. */
    private void blend(int x, int z, double[] column) {
        int i = x / Islands.STEP;
        int k = z / Islands.STEP;
        double fx = x % Islands.STEP / (double) Islands.STEP;
        double fz = z % Islands.STEP / (double) Islands.STEP;
        for (int j = 0; j < Islands.LAYERS; j++) {
            column[j] = (corner(i, j, k) * (1 - fx) + corner(i + 1, j, k) * fx) * (1 - fz) + (corner(i, j, k + 1) * (1 - fx) + corner(i + 1, j, k + 1) * fx) * fz;
        }
    }

    private double corner(int i, int j, int k) {
        return density[(i * corners + k) * Islands.LAYERS + j];
    }

    private static boolean solid(double[] column, int y) {
        int j = y / Islands.RISE;
        double f = y % Islands.RISE / (double) Islands.RISE;
        return column[j] * (1 - f) + column[j + 1] * f > 0;
    }

    /** Every solid block of a column, from the bottom of the world up. */
    boolean[] rock(int x, int z) {
        boolean[] rock = new boolean[(Islands.LAYERS - 1) * Islands.RISE];
        if (contains(x, z)) {
            double[] column = new double[Islands.LAYERS];
            blend(x - minX, z - minZ, column);
            for (int y = 0; y < rock.length; y++) {
                rock[y] = solid(column, y);
            }
        }
        return rock;
    }

    /** Two sweeps are enough for a good guess at the distance to the closest 0. */
    private void spread(short[] distance) {
        for (int i = 0; i < distance.length; i++) {
            distance[i] = (short) least(distance, i, -1);
        }
        for (int i = distance.length - 1; i >= 0; i--) {
            distance[i] = (short) least(distance, i, 1);
        }
    }

    private int least(short[] distance, int i, int way) {
        int x = i % size + way;
        int z = i / size + way;
        int now = distance[i];
        boolean beside = x >= 0 && x < size;
        if (beside) {
            now = Math.min(now, distance[i + way] + 3);
        }
        if (z >= 0 && z < size) {
            now = Math.min(now, distance[i + way * size] + 3);
            if (beside) {
                now = Math.min(now, distance[i + way * (size + 1)] + 4);
            }
            if (x - 2 * way >= 0 && x - 2 * way < size) {
                now = Math.min(now, distance[i + way * (size - 1)] + 4);
            }
        }
        return now;
    }

    private void count() {
        int[] open = new int[size * size];
        Arrays.fill(isle, (short) -1);
        for (int start = 0; start < top.length; start++) {
            if (top[start] == 0 || isle[start] >= 0) {
                continue;
            }
            int number = isles.size();
            int last = 0;
            int best = -1;
            open[last++] = start;
            isle[start] = (short) number;
            for (int next = 0; next < last; next++) {
                int at = open[next];
                if (Math.hypot(minX + at % size - city.x(), minZ + at / size - city.z()) < CORE && (best < 0 || inland[at] > inland[best])) {
                    best = at;
                }
                for (int[] side : SIDES) {
                    int x = at % size + side[0];
                    int z = at / size + side[1];
                    int to = x + z * size;
                    if (x >= 0 && z >= 0 && x < size && z < size && top[to] > 0 && isle[to] < 0) {
                        isle[to] = (short) number;
                        open[last++] = to;
                    }
                }
            }
            best = best < 0 ? start : best;
            isles.add(new Isle(number, last, minX + best % size, minZ + best / size, inland[best] / 3.0));
        }
    }

    boolean contains(int x, int z) {
        return x >= minX && z >= minZ && x < minX + size && z < minZ + size;
    }

    int index(int x, int z) {
        return x - minX + (z - minZ) * size;
    }

    boolean isLand(int x, int z) {
        return contains(x, z) && top[index(x, z)] > 0;
    }

    int top(int x, int z) {
        return contains(x, z) ? top[index(x, z)] : 0;
    }

    int under(int x, int z) {
        return contains(x, z) ? under[index(x, z)] : 0;
    }

    /** Distance to the closest edge of the island in blocks, 0 beyond it. */
    double inland(int x, int z) {
        return contains(x, z) ? inland[index(x, z)] / 3.0 : 0;
    }

    /** Distance to the closest land in blocks, 0 on it. */
    double offshore(int x, int z) {
        return contains(x, z) ? offshore[index(x, z)] / 3.0 : 999;
    }

    /** The number of the island here, or -1. */
    int isle(int x, int z) {
        return contains(x, z) ? isle[index(x, z)] : -1;
    }

    /** Height of the land around this place, evened out, or 0 if there is none. */
    double smooth(int x, int z, int reach) {
        int sum = 0;
        int count = 0;
        for (int dx = -reach; dx <= reach; dx++) {
            for (int dz = -reach; dz <= reach; dz++) {
                int here = top(x + dx, z + dz);
                sum += here;
                count += here > 0 ? 1 : 0;
            }
        }
        return count == 0 ? 0 : sum / (double) count;
    }
}
