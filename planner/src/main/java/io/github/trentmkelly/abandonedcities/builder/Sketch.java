package io.github.trentmkelly.abandonedcities.builder;

import java.util.List;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;

/** One chunk of a city in the End while it is being drawn. Whatever is not drawn is as nature made it. */
final class Sketch {

    /** Nothing is built at this height or above. */
    static final int HEIGHT = 224;
    static final String ROCK = "end_stone";

    /** Many sketches are kept at once, so they hold the numbers of blocks instead of their names. */
    private static final ConcurrentHashMap<String, Short> NUMBERS = new ConcurrentHashMap<>();
    private static final List<String> NAMES = new CopyOnWriteArrayList<>();

    final int minX;
    final int minZ;
    private final short[] cells = new short[256 * HEIGHT];
    private final boolean[][] rock = new boolean[256][];

    Sketch(IslandMap land, int chunkX, int chunkZ) {
        this.minX = chunkX << 4;
        this.minZ = chunkZ << 4;
        for (int i = 0; i < 256; i++) {
            rock[i] = land.rock(minX + i % 16, minZ + i / 16);
        }
    }

    /** The same land, with nothing drawn on it yet. */
    Sketch(Sketch other) {
        this.minX = other.minX;
        this.minZ = other.minZ;
        System.arraycopy(other.rock, 0, rock, 0, 256);
    }

    private static short number(String block) {
        Short known = NUMBERS.get(block);
        if (known != null) {
            return known;
        }
        synchronized (NAMES) {
            return NUMBERS.computeIfAbsent(block, name -> {
                NAMES.add(name);
                return (short) NAMES.size();
            });
        }
    }

    boolean contains(int x, int z) {
        return x >> 4 == minX >> 4 && z >> 4 == minZ >> 4;
    }

    void set(int x, int y, int z, String block) {
        if (contains(x, z) && y > 0 && y < HEIGHT) {
            cells[(x & 15) + (z & 15) * 16 + y * 256] = number(block);
        }
    }

    /** Only where nothing was drawn and no rock is. */
    void add(int x, int y, int z, String block) {
        if (contains(x, z) && y > 0 && y < HEIGHT && at(x, y, z).equals(Decay.AIR)) {
            set(x, y, z, block);
        }
    }

    boolean isRock(int x, int y, int z) {
        boolean[] column = rock[(x & 15) + (z & 15) * 16];
        return y >= 0 && y < column.length && column[y];
    }

    String natural(int x, int y, int z) {
        return isRock(x, y, z) ? ROCK : Decay.AIR;
    }

    /** What was drawn here, or null. The place must be inside this chunk. */
    String drawn(int x, int y, int z) {
        int number = y < 0 || y >= HEIGHT ? 0 : cells[(x & 15) + (z & 15) * 16 + y * 256];
        return number == 0 ? null : NAMES.get(number - 1);
    }

    /** Whatever is here, drawn or not, as in {@link Design}. The place must be inside this chunk. */
    String at(int x, int y, int z) {
        String drawn = drawn(x, y, z);
        return drawn != null ? drawn : natural(x, y, z);
    }
}
