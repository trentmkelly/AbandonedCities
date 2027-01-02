package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.FakeEnd;
import io.github.trentmkelly.abandonedcities.planner.FakeNether;
import io.github.trentmkelly.abandonedcities.planner.NetherTerrain;
import io.github.trentmkelly.abandonedcities.planner.Terrain;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Pattern;
import java.util.stream.IntStream;

/** A square of generated blocks, and a walker that moves through it roughly as a player could. */
final class TestWorld {

    private static final int MARGIN = 3;
    private static final Map<String, Boolean> PASSABLE = new ConcurrentHashMap<>();
    private static final Pattern THIN = Pattern.compile("^(air|light|water|lava|cobweb|soul_fire|crimson_roots|warped_roots|crimson_fungus|warped_fungus|nether_sprouts|weeping_vines|twisting_vines|bush|fern|large_fern|dead_bush|flower_pot|potted_[a-z_]+|leaf_litter|lever|sugar_cane|bamboo|end_rod|pointed_dripstone|tripwire_hook|tripwire|redstone_wire|sea_pickle|hanging_roots|cave_vines|cave_vines_plant|spore_blossom|torchflower|glow_lichen"
            + "|dandelion|poppy|cornflower|azure_bluet|oxeye_daisy|allium|lily_of_the_valley|lilac|peony|wildflowers|ladder|vine|scaffolding)$"
            + "|_carpet$|_door$|_fence_gate$|_button$|_plate$|_sign$|_banner$|torch$|rail$|_grass$|_bush$|_sapling$|_tulip$|_mushroom$|_shelf$|_rod$|_coral$|_coral_fan$|_petals$");

    final int minX;
    final int minZ;
    final int size;
    private final Terrain terrain;
    private final String[] blocks;
    private final int bottom;
    private final int height;
    final Set<String> loot = new HashSet<>();
    /** Everybody who lives here. */
    final List<Resident> residents = new ArrayList<>();

    record Resident(String kind, String job, int x, int y, int z) {
    }

    TestWorld(Terrain terrain, WorldBuilder builder, int x, int z, int radius, boolean intact) {
        this(terrain, builder, x, z, radius, new Mood(intact ? Mood.WHOLE : Mood.RUINED, false));
    }

    /** @param radius  in chunks */
    TestWorld(Terrain terrain, WorldBuilder builder, int x, int z, int radius, Mood mood) {
        this(terrain, builder, x, z, radius, mood, 0);
    }

    TestWorld(Terrain terrain, WorldBuilder builder, int x, int z, int radius, Mood mood, int spawners) {
        this.terrain = terrain;
        this.minX = (x >> 4) - radius << 4;
        this.minZ = (z >> 4) - radius << 4;
        this.size = (radius * 2 + 1) * 16;
        // Cities of the End are so wide that only the layers they use fit into memory
        this.bottom = terrain instanceof FakeEnd ? 0 : -64;
        this.height = terrain instanceof FakeEnd ? 160 : 372;
        this.blocks = new String[size * size * height];
        IntStream.range(0, (radius * 2 + 1) * (radius * 2 + 1)).parallel().forEach(i -> {
            Chunk chunk = new Chunk(minX + i % (radius * 2 + 1) * 16, minZ + i / (radius * 2 + 1) * 16);
            builder.build(() -> chunk, chunk.minX, chunk.minZ, mood, spawners);
        });
    }

    /** Only this design, on level ground whose first empty layer is 1, exactly as it was drawn. */
    TestWorld(Design design, Skin skin, int turns) {
        this.terrain = null;
        this.minX = -MARGIN;
        this.minZ = -MARGIN;
        this.size = design.size + MARGIN * 2;
        this.bottom = -64;
        this.height = 372;
        this.blocks = new String[size * size * height];
        for (int x = minX; x < minX + size; x++) {
            for (int z = minZ; z < minZ + size; z++) {
                for (int y = design.bottom; y < Math.max(design.top, 1); y++) {
                    String drawn = design.at(x, y, z, turns);
                    blocks[index(x, y, z)] = drawn == null ? y <= 0 ? "dirt" : null : drawn.startsWith(Building.LOOT) ? "chest" : drawn.startsWith(Design.LIFE) ? null : skin.block(drawn);
                }
            }
        }
    }

    private final class Chunk implements Canvas {

        private final int minX;
        private final int minZ;

        Chunk(int minX, int minZ) {
            this.minX = minX;
            this.minZ = minZ;
            if (terrain instanceof FakeEnd end) {
                boolean[][] rock = end.chunk(minX, minZ);
                for (int i = 0; i < 256; i++) {
                    for (int y = 0; y < rock[i].length; y++) {
                        if (rock[i][y]) {
                            set(minX + i % 16, y, minZ + i / 16, "end_stone");
                        }
                    }
                }
                return;
            }
            FakeNether nether = terrain instanceof NetherTerrain ? new FakeNether(7) : null;
            for (int x = minX; x < minX + 16; x++) {
                for (int z = minZ; z < minZ + 16; z++) {
                    if (nether != null) {
                        int[] cave = nether.caveAt(x, z);
                        for (int y = 0; y < 128; y++) {
                            set(x, y, z, nether.blockAt(cave, y));
                        }
                        continue;
                    }
                    int surface = surface(x, z);
                    for (int y = bottom; y < Math.max(surface, terrain.seaLevel()); y++) {
                        set(x, y, z, y < surface ? "stone" : "water");
                    }
                }
            }
        }

        @Override
        public int minX() {
            return minX;
        }

        @Override
        public int minZ() {
            return minZ;
        }

        @Override
        public int surface(int x, int z) {
            return (int) Math.round(terrain.height(x, z));
        }

        @Override
        public String topBlock(int x, int z) {
            return "grass_block";
        }

        @Override
        public boolean isSolid(int x, int y, int z) {
            return !passable(at(x, y, z));
        }

        @Override
        public void set(int x, int y, int z, String block) {
            if (x >> 4 == minX >> 4 && z >> 4 == minZ >> 4 && y >= bottom && y < bottom + height) {
                blocks[index(x, y, z)] = block;
            }
        }

        @Override
        public void life(int x, int y, int z, String kind, String job) {
            if (x >> 4 == minX >> 4 && z >> 4 == minZ >> 4) {
                synchronized (residents) {
                    residents.add(new Resident(kind, job, x, y, z));
                }
            }
        }

        @Override
        public void container(int x, int y, int z, String block, String table) {
            set(x, y, z, block);
            synchronized (loot) {
                loot.add(table);
            }
        }
    }

    int hash() {
        return Arrays.hashCode(blocks);
    }

    Set<String> names() {
        Set<String> names = new HashSet<>(Arrays.asList(blocks));
        names.remove(null);
        return names;
    }

    private int index(int x, int y, int z) {
        return x - minX + (z - minZ) * size + (y - bottom) * size * size;
    }

    boolean contains(int x, int z) {
        return x >= minX && z >= minZ && x < minX + size && z < minZ + size;
    }

    String at(int x, int y, int z) {
        if (!contains(x, z) || y < bottom || y >= bottom + height) {
            return "bedrock";
        }
        String block = blocks[index(x, y, z)];
        return block == null ? "air" : block;
    }

    static boolean passable(String block) {
        return PASSABLE.computeIfAbsent(block, name -> THIN.matcher(Skin.nameOf(name)).find()
                || name.endsWith("_trapdoor") || name.contains("_trapdoor[") && (name.contains("open=true") || !name.contains("half=top"))
                || name.startsWith("snow[layers=1]") || name.startsWith("snow[layers=2]") || name.startsWith("snow[layers=3]"));
    }

    private static boolean climbable(String block) {
        return block.startsWith("ladder") || block.startsWith("vine") || block.startsWith("scaffolding");
    }

    /** Height of the block's top in half blocks, for standing on. */
    private static int halves(String block) {
        return block.contains("_slab") && !block.contains("type=top") && !block.contains("type=double") || block.startsWith("snow[") || block.contains("_bed[") ? 1
                : block.contains("_fence") || block.contains("_wall") && !block.contains("_wall_") ? 3 : 2;
    }

    /** Every position, as feet at a whole or half block, that can be reached from these starting columns. */
    Set<Long> walk(Map<Integer, Integer> starts) {
        Set<Long> seen = new HashSet<>();
        Deque<long[]> open = new ArrayDeque<>();
        starts.forEach((column, height) -> {
            int x = minX + column % size;
            int z = minZ + column / size;
            visit(seen, open, x, height, z);
        });
        while (!open.isEmpty()) {
            long[] at = open.poll();
            int x = (int) at[0];
            int feet = (int) at[1];
            int z = (int) at[2];
            for (int[] side : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                int nx = x + side[0];
                int nz = z + side[1];
                for (int next = feet + 2; next >= feet - 6; next--) {
                    if (stands(nx, next, nz) && clear(nx, nz, Math.max(feet, next) , 4) && clear(x, z, feet, Math.max(4, next - feet + 4))) {
                        visit(seen, open, nx, next, nz);
                        break;
                    }
                }
            }
            int y = Math.floorDiv(feet, 2);
            if (climbable(at(x, y, z))) {
                visit(seen, open, x, (y + 1) * 2, z);
            }
            if (climbable(at(x, y - 1, z))) {
                visit(seen, open, x, (y - 1) * 2, z);
            }
        }
        return seen;
    }

    private void visit(Set<Long> seen, Deque<long[]> open, int x, int feet, int z) {
        if (contains(x, z) && seen.add(key(x, feet, z))) {
            open.add(new long[]{x, feet, z});
        }
    }

    static long key(int x, int feet, int z) {
        return ((long) x & 0x3ffffff) << 38 | ((long) z & 0x3ffffff) << 12 | feet + 512;
    }

    boolean stands(int x, int feet, int z) {
        String under = at(x, Math.floorDiv(feet - 1, 2), z);
        if (climbable(at(x, Math.floorDiv(feet, 2), z))) {
            return true;
        }
        return !passable(under) && halves(under) < 3 && Math.floorDiv(feet - 1, 2) * 2 + halves(under) == feet;
    }

    /** True if nothing is in the way for this many half blocks upwards. */
    boolean clear(int x, int z, int feet, int halves) {
        for (int y = Math.floorDiv(feet, 2); y * 2 < feet + halves; y++) {
            String block = at(x, y, z);
            boolean standingInIt = y * 2 < feet && !passable(block) && y * 2 + halves(block) <= feet;
            boolean stairs = block.contains("_stairs") && y * 2 >= feet - 2 && y * 2 < feet;
            if (!passable(block) && !standingInIt && !stairs) {
                return false;
            }
        }
        return true;
    }

    /** Columns whose street surface is known, for {@link #walk}. */
    Map<Integer, Integer> standingPlaces(int x, int z, int radius, int near) {
        Map<Integer, Integer> places = new HashMap<>();
        List<int[]> columns = new ArrayList<>();
        for (int dx = -radius; dx <= radius; dx++) {
            for (int dz = -radius; dz <= radius; dz++) {
                columns.add(new int[]{x + dx, z + dz});
            }
        }
        for (int[] c : columns) {
            for (int feet = near + 4; feet > near - 4; feet--) {
                if (contains(c[0], c[1]) && stands(c[0], feet, c[1]) && clear(c[0], c[1], feet, 4)) {
                    places.put(c[0] - minX + (c[1] - minZ) * size, feet);
                    break;
                }
            }
        }
        return places;
    }
}
