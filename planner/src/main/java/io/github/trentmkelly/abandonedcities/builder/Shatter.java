package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Memo;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiFunction;

/**
 * Takes a finished city apart. Around a few places everything, houses and rock alike, is cut into pieces a dozen blocks wide, which hang where
 * they were a moment after it happened. The same city can also be put together again, one part of it at a time.
 */
final class Shatter {

    private static final int WIDE = 13;
    private static final int HIGH = 12;
    /** Below this strain things hold together. */
    private static final double HOLDS = 0.05;
    /** No piece moves further than this many chunks. */
    private static final int REACH = 2;
    private static final int FURTHEST = 30;
    /** From how far below their place the pieces that are gone return. */
    private static final int FALLEN = 48;
    private static final int[][] SIDES = {{0, 1, 0}, {0, -1, 0}, {1, 0, 0}, {-1, 0, 0}, {0, 0, 1}, {0, 0, -1}};

    /** A piece, by the box of space that its middle is in, and how far it moved. Gone ones fell into the void. */
    private record Shard(int cx, int cy, int cz, double x, double y, double z, int part, double strain, int dx, int dy, int dz, boolean gone) {

        boolean isLoose() {
            return strain > HOLDS;
        }
    }

    /** The blocks of one chunk that belong to a piece, packed as in {@link #pack}. Crumbs came off its edges, and only a few of them are still around. */
    private record Piece(Shard shard, int[] blocks, int[] crumbs) {
    }

    private record Where(int x, int z) {
    }

    private record Box(int x, int y, int z) {
    }

    private final BrokenLayout layout;
    private final long luck;
    private final Memo<Where, List<Piece>> pieces = new Memo<>(300);
    private final Memo<Box, Shard> shards = new Memo<>(6000);

    Shatter(BrokenLayout layout) {
        this.layout = layout;
        this.luck = layout.city.luck();
    }

    /** Whether anything in this chunk is different from the whole city, or was at any time. */
    boolean touches(int chunkX, int chunkZ) {
        double x = (chunkX << 4) + 8;
        double z = (chunkZ << 4) + 8;
        return layout.zones.stream().anyMatch(zone -> Math.hypot(zone.x() - x, zone.z() - z) < zone.radius() + 12 + FURTHEST + 10);
    }

    /**
     * What is left of a chunk.
     *
     * @param mended  one bit for each part that is whole again
     * @param whole  gives chunks of the finished city by their position
     */
    Sketch broken(int chunkX, int chunkZ, int mended, BiFunction<Integer, Integer, Sketch> whole) {
        Sketch before = whole.apply(chunkX, chunkZ);
        if (!touches(chunkX, chunkZ)) {
            return before;
        }
        Sketch result = new Sketch(before);
        for (int y = 1; y < Sketch.HEIGHT; y++) {
            for (int i = 0; i < 256; i++) {
                int x = result.minX + i % 16;
                int z = result.minZ + i / 16;
                String drawn = before.drawn(x, y, z);
                if (drawn != null) {
                    result.set(x, y, z, drawn);
                }
            }
        }
        for (Piece piece : pieces(chunkX, chunkZ)) {
            if ((mended >> piece.shard.part & 1) == 0) {
                for (int[] blocks : new int[][]{piece.blocks, piece.crumbs}) {
                    for (int at : blocks) {
                        result.set(result.minX + (at & 15), at >> 8, result.minZ + (at >> 4 & 15), Decay.AIR);
                    }
                }
            }
        }
        List<Piece> near = new ArrayList<>();
        Map<Piece, Sketch> from = new HashMap<>();
        for (int dx = -REACH; dx <= REACH; dx++) {
            for (int dz = -REACH; dz <= REACH; dz++) {
                for (Piece piece : pieces(chunkX + dx, chunkZ + dz)) {
                    if ((mended >> piece.shard.part & 1) == 0 && !piece.shard.gone) {
                        near.add(piece);
                        from.put(piece, whole.apply(chunkX + dx, chunkZ + dz));
                    }
                }
            }
        }
        near.sort(Comparator.<Piece>comparingInt(piece -> piece.shard.cy).thenComparingInt(piece -> piece.shard.cx).thenComparingInt(piece -> piece.shard.cz));
        for (Piece piece : near) {
            move(result, from.get(piece), piece.blocks, piece.shard.dx, piece.shard.dy, piece.shard.dz);
        }
        for (Piece piece : near) {
            for (int at : piece.crumbs) {
                if ((at * 40503 >>> 7 & 7) != 0) {
                    continue;
                }
                // Small bits flew further
                double far = 1.3 + (at * 7919L & 255) / 340.0;
                move(result, from.get(piece), new int[]{at}, (int) (piece.shard.dx * far), (int) (piece.shard.dy * far) + (at * 31 & 3), (int) (piece.shard.dz * far));
            }
        }
        return result;
    }

    /** See {@link BrokenSite#flights}. Only blocks that can be seen take part. */
    List<BrokenSite.Flight> flights(int chunkX, int chunkZ, int before, int after, Sketch whole, int most) {
        List<BrokenSite.Flight> all = new ArrayList<>();
        for (Piece piece : pieces(chunkX, chunkZ)) {
            Shard shard = piece.shard;
            if (((after & ~before) >> shard.part & 1) == 0) {
                continue;
            }
            for (int at : piece.blocks) {
                int x = whole.minX + (at & 15);
                int y = at >> 8;
                int z = whole.minZ + (at >> 4 & 15);
                String block = whole.at(x, y, z);
                if (!isLost(block) && isSeen(whole, x, y, z)) {
                    all.add(shard.gone ? new BrokenSite.Flight(x + shard.dx, y - FALLEN, z + shard.dz, x, y, z, block)
                            : new BrokenSite.Flight(x + shard.dx, y + shard.dy, z + shard.dz, x, y, z, block));
                }
            }
        }
        if (all.size() <= most) {
            return all;
        }
        List<BrokenSite.Flight> some = new ArrayList<>();
        for (int i = 0; i < most; i++) {
            some.add(all.get((int) ((i + Rand.roll(luck, chunkX, i, chunkZ)) * all.size() / most)));
        }
        return some;
    }

    /** See {@link BrokenSite#homeOf}. */
    int[] homeOf(int x, int y, int z, int before, int after) {
        for (int dx = -REACH; dx <= REACH; dx++) {
            for (int dz = -REACH; dz <= REACH; dz++) {
                int chunkX = (x >> 4) + dx;
                int chunkZ = (z >> 4) + dz;
                for (Piece piece : pieces(chunkX, chunkZ)) {
                    Shard shard = piece.shard;
                    int homeX = x - shard.dx;
                    int homeZ = z - shard.dz;
                    if (((after & ~before) >> shard.part & 1) == 0 || shard.gone || homeX >> 4 != chunkX || homeZ >> 4 != chunkZ) {
                        continue;
                    }
                    int at = pack(homeX, y - shard.dy, homeZ);
                    if (Arrays.stream(piece.blocks).anyMatch(block -> block == at)) {
                        return new int[]{homeX, y - shard.dy, homeZ};
                    }
                }
            }
        }
        return null;
    }

    private static boolean isSeen(Sketch sketch, int x, int y, int z) {
        for (int[] side : SIDES) {
            if (sketch.contains(x + side[0], z + side[2]) && sketch.at(x + side[0], y + side[1], z + side[2]).equals(Decay.AIR)) {
                return true;
            }
        }
        return false;
    }

    /** Whether a block did not survive, because it holds something or needs what is around it. */
    private static boolean isLost(String block) {
        return block.equals(Decay.AIR) || block.startsWith(Building.LOOT) || block.startsWith(Design.LIFE) || block.startsWith(Design.SOCKET)
                || block.startsWith("water") || block.contains("waterlogged=true");
    }

    private static void move(Sketch to, Sketch from, int[] blocks, int dx, int dy, int dz) {
        for (int at : blocks) {
            int x = from.minX + (at & 15);
            int y = at >> 8;
            int z = from.minZ + (at >> 4 & 15);
            if (!to.contains(x + dx, z + dz)) {
                continue;
            }
            String block = from.at(x, y, z);
            if (!isLost(block)) {
                to.add(x + dx, y + dy, z + dz, block);
            }
        }
    }

    private static int pack(int x, int y, int z) {
        return x & 15 | (z & 15) << 4 | y << 8;
    }

    private List<Piece> pieces(int chunkX, int chunkZ) {
        return pieces.get(new Where(chunkX, chunkZ), () -> cut(chunkX, chunkZ));
    }

    /** Finds out which block of a chunk belongs to which piece. */
    private List<Piece> cut(int chunkX, int chunkZ) {
        int minX = chunkX << 4;
        int minZ = chunkZ << 4;
        if (layout.zones.stream().noneMatch(zone -> Math.hypot(zone.x() - minX - 8, zone.z() - minZ - 8) < zone.radius() + 28)) {
            return List.of();
        }
        Map<Shard, IntList> blocks = new HashMap<>();
        Map<Shard, IntList> crumbs = new HashMap<>();
        Shard[] around = new Shard[27];
        for (int x = minX; x < minX + 16; x++) {
            for (int z = minZ; z < minZ + 16; z++) {
                if (layout.freedom(x, z) < 0.12) {
                    continue;
                }
                int boxY = Integer.MIN_VALUE;
                boolean any = false;
                for (int y = 1; y < Sketch.HEIGHT; y++) {
                    if (Math.floorDiv(y, HIGH) != boxY) {
                        boxY = Math.floorDiv(y, HIGH);
                        any = false;
                        for (int i = 0; i < 27; i++) {
                            around[i] = shard(Math.floorDiv(x, WIDE) + i % 3 - 1, boxY + i / 9 - 1, Math.floorDiv(z, WIDE) + i / 3 % 3 - 1);
                            any |= around[i].isLoose();
                        }
                    }
                    if (!any) {
                        continue;
                    }
                    double first = Double.MAX_VALUE;
                    double second = Double.MAX_VALUE;
                    Shard own = null;
                    for (Shard shard : around) {
                        double dx = x - shard.x;
                        double dy = y - shard.y;
                        double dz = z - shard.z;
                        double distance = dx * dx + dy * dy + dz * dz;
                        if (distance < first) {
                            second = first;
                            first = distance;
                            own = shard;
                        } else if (distance < second) {
                            second = distance;
                        }
                    }
                    if (own == null || !own.isLoose()) {
                        continue;
                    }
                    double roll = Rand.roll(luck, x, y, z);
                    boolean edge = Math.sqrt(second) - Math.sqrt(first) < 0.5 + own.strain * 0.9 + roll * 0.5;
                    if (!edge || roll < 0.2) {
                        blocks.computeIfAbsent(own, key -> new IntList()).add(pack(x, y, z));
                    } else {
                        crumbs.computeIfAbsent(own, key -> new IntList()).add(pack(x, y, z));
                    }
                }
            }
        }
        List<Piece> result = new ArrayList<>();
        blocks.keySet().stream().sorted(Comparator.comparingInt(Shard::cy).thenComparingInt(Shard::cx).thenComparingInt(Shard::cz)).forEach(shard ->
                result.add(new Piece(shard, blocks.get(shard).toArray(), crumbs.getOrDefault(shard, new IntList()).toArray())));
        // Pieces so thin that nothing but crumbs is left of them
        crumbs.forEach((shard, list) -> {
            if (!blocks.containsKey(shard)) {
                result.add(new Piece(shard, new int[0], list.toArray()));
            }
        });
        return result;
    }

    private Shard shard(int cx, int cy, int cz) {
        return shards.get(new Box(cx, cy, cz), () -> {
            Rand rand = Rand.at(luck, "shard" + cy, cx, cz);
            double x = (cx + rand.between(0.15, 0.85)) * WIDE;
            double y = (cy + rand.between(0.15, 0.85)) * HIGH;
            double z = (cz + rand.between(0.15, 0.85)) * WIDE;
            double strain = layout.strain(x, y, z);
            BrokenLayout.Zone zone = layout.zones.stream().max(Comparator.comparingDouble(each -> (each.radius() - Math.hypot(each.x() - x, each.z() - z)) / each.radius())).orElse(null);
            int part = layout.partAt(x, z);
            if (zone == null || strain <= HOLDS) {
                return new Shard(cx, cy, cz, x, y, z, part, 0, 0, 0, 0, false);
            }
            double angle = Math.atan2(z - zone.z(), x - zone.x()) + rand.between(-0.6, 0.6);
            double force = Math.pow(strain, 1.25);
            double away = force * rand.between(9, 24);
            double up = y > zone.y() - 14 ? force * rand.between(3, 26) - 1 : -force * rand.between(2, 24);
            boolean gone = rand.chance(0.08 + strain * 0.34);
            return new Shard(cx, cy, cz, x, y, z, part, strain, (int) Math.round(Math.cos(angle) * away), (int) Math.round(up), (int) Math.round(Math.sin(angle) * away), gone);
        });
    }

    /** Grows as needed. */
    private static final class IntList {

        private int[] items = new int[64];
        private int size;

        void add(int item) {
            if (size == items.length) {
                items = Arrays.copyOf(items, size * 2);
            }
            items[size++] = item;
        }

        int[] toArray() {
            return Arrays.copyOf(items, size);
        }
    }
}
