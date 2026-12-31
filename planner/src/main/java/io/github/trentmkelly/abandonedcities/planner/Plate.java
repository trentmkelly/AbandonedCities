package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.CityMap.Ink;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

import static io.github.trentmkelly.abandonedcities.planner.CityMap.SIZE;

/** What maps are drawn on: lettering, a border and a compass for pictures made of {@link Ink}. */
record Plate(Ink[] pixels) {

    private static final String[] ARROW = {"....#....", "...###...", "..#####..", ".#######.", "....#....", "....#...."};

    static boolean isWet(Ink ink) {
        return ink == Ink.WATER || ink == Ink.SHORE;
    }

    /** Null beyond the edge. */
    Ink at(int x, int z) {
        return x >= 0 && z >= 0 && x < SIZE && z < SIZE ? pixels[x + z * SIZE] : null;
    }

    void set(int x, int z, Ink ink) {
        if (x >= 0 && z >= 0 && x < SIZE && z < SIZE) {
            pixels[x + z * SIZE] = ink;
        }
    }

    void fill(int x, int z, int width, int height, Ink ink) {
        for (int dx = 0; dx < width; dx++) {
            for (int dz = 0; dz < height; dz++) {
                set(x + dx, z + dz, ink);
            }
        }
    }

    void border() {
        for (int i = 0; i < SIZE; i++) {
            set(i, 0, Ink.TOWER);
            set(i, SIZE - 1, Ink.TOWER);
            set(0, i, Ink.TOWER);
            set(SIZE - 1, i, Ink.TOWER);
        }
    }

    /** Nine wide and twelve high. */
    void compass(int x, int z) {
        for (int row = 0; row < ARROW.length; row++) {
            for (int column = 0; column < ARROW[row].length(); column++) {
                if (ARROW[row].charAt(column) == '#') {
                    set(x + column, z + 6 + row, Ink.FRAME);
                }
            }
        }
        write("N", x + 2, z);
    }

    void write(String text, int x, int z) {
        letters(text, x, z, 0, 0, Ink.FRAME);
    }

    /** With a pale rim, so that it can be read on any ground. */
    void writeOnLand(String text, int x, int z) {
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                letters(text, x, z, dx, dz, Ink.LABEL);
            }
        }
        write(text, x, z);
    }

    private void letters(String text, int x, int z, int dx, int dz, Ink ink) {
        int at = x + dx;
        for (char letter : text.toCharArray()) {
            String[] rows = Lettering.rows(letter);
            for (int row = 0; row < rows.length; row++) {
                for (int column = 0; column < rows[row].length(); column++) {
                    if (rows[row].charAt(column) == '#') {
                        set(at + column, z + dz + row, ink);
                    }
                }
            }
            at += rows[0].length() + 1;
        }
    }

    /** The place at the edge where something of this size hides least, clear of these rectangles if possible. */
    int[] emptiest(int width, int height, List<int[]> taken) {
        int far = SIZE - 3;
        int[][] spots = {{3, 3}, {far - width, 3}, {3, far - height}, {far - width, far - height}, {(SIZE - width) / 2, 3}, {(SIZE - width) / 2, far - height}};
        int[] best = null;
        int least = Integer.MAX_VALUE;
        for (int[] spot : spots) {
            int hidden = taken.stream().mapToInt(other -> overlap(new int[]{spot[0] - 1, spot[1] - 1, width + 2, height + 2}, other)).sum() * 100;
            for (int x = spot[0]; x < spot[0] + width; x++) {
                for (int z = spot[1]; z < spot[1] + height; z++) {
                    Ink ink = at(x, z);
                    hidden += ink == Ink.PAPER ? 0 : ink == Ink.WATER || ink == Ink.HILL || ink == Ink.MOUNTAIN ? 1 : 4;
                }
            }
            if (hidden < least) {
                least = hidden;
                best = spot;
            }
        }
        return best;
    }

    /** Pixels that two rectangles, given as x, z, width and height, have in common. */
    static int overlap(int[] a, int[] b) {
        return Math.max(0, Math.min(a[0] + a[2], b[0] + b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[1] + a[3], b[1] + b[3]) - Math.max(a[1], b[1]));
    }

    /** Turns every body of water, or every island, with fewer pixels than this into what is around it. */
    static void drop(Ink[] land, boolean water, int smallest) {
        boolean[] seen = new boolean[land.length];
        for (int start = 0; start < land.length; start++) {
            if (seen[start] || (land[start] == Ink.WATER) != water) {
                continue;
            }
            List<Integer> lake = new ArrayList<>(List.of(start));
            seen[start] = true;
            for (int next = 0; next < lake.size(); next++) {
                int x = lake.get(next) % SIZE;
                int z = lake.get(next) / SIZE;
                for (int nz = Math.max(0, z - 1); nz <= Math.min(SIZE - 1, z + 1); nz++) {
                    for (int nx = Math.max(0, x - 1); nx <= Math.min(SIZE - 1, x + 1); nx++) {
                        int near = nx + nz * SIZE;
                        if (!seen[near] && (land[near] == Ink.WATER) == water) {
                            seen[near] = true;
                            lake.add(near);
                        }
                    }
                }
            }
            if (lake.size() < smallest) {
                lake.forEach(pixel -> land[pixel] = water ? Ink.PAPER : Ink.WATER);
            }
        }
    }

    void shores() {
        for (int i = 0; i < pixels.length; i++) {
            int x = i % SIZE;
            int z = i / SIZE;
            if (pixels[i] == Ink.WATER && (isLand(x - 1, z) || isLand(x + 1, z) || isLand(x, z - 1) || isLand(x, z + 1))) {
                pixels[i] = Ink.SHORE;
            }
        }
    }

    private boolean isLand(int x, int z) {
        Ink ink = at(x, z);
        return ink != null && !isWet(ink);
    }

    void turnToLava() {
        Arrays.setAll(pixels, i -> pixels[i] == Ink.WATER ? Ink.LAVA : pixels[i] == Ink.SHORE ? Ink.LAVA_SHORE : pixels[i]);
    }
}
