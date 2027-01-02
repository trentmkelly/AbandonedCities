package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.Arrays;
import java.util.Comparator;

import static io.github.trentmkelly.abandonedcities.builder.Decay.AIR;

/** A {@link Design} on its plot in a city: turned to face the street, in local materials, and ruined. */
final class Designed implements Structure {

    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    private static final int LONGEST_WALK = 10;

    final Design design;
    private final Skin skin;
    private final Decay decay;
    private final int minX;
    private final int minZ;
    private final int floor;
    private final int turns;
    private final int walk;
    private final int luck;

    private final boolean dry;
    private final boolean ruined;
    private final int cutX;
    private final int cutZ;
    private final double cutBase;
    private final double cutSlope;
    /** These are null unless it came down altogether. */
    private final Rubble rubble;
    private final Palette palette;
    /** How much stood on each column, smoothed, and which chest was in it. */
    private double[] weight;
    private String[] chests;
    private int[] filled;

    /**
     * @param minX   the plot's lowest corner
     * @param turns  clockwise quarter turns; none leaves the front in the south
     * @param walk   blocks between the plot and the street
     */
    Designed(long seed, Design design, Skin skin, Decay decay, int minX, int minZ, int floor, int turns, int walk) {
        this(seed, design, skin, decay, null, minX, minZ, floor, turns, walk);
    }

    /** @param palette  what its rubble is mixed with, or null for something that never falls into a heap */
    Designed(long seed, Design design, Skin skin, Decay decay, Palette palette, int minX, int minZ, int floor, int turns, int walk) {
        this(seed, design, skin, decay, palette, minX, minZ, floor, turns, walk, false);
    }

    /** Something that years wear down, but that is too big to fall over, and too deep in the water to run dry. */
    static Designed lasting(long seed, Design design, Skin skin, Decay decay, int minX, int minZ, int floor, int turns) {
        return new Designed(seed, design, skin, decay, null, minX, minZ, floor, turns, 0, true);
    }

    private Designed(long seed, Design design, Skin skin, Decay decay, Palette palette, int minX, int minZ, int floor, int turns, int walk, boolean lasting) {
        this.design = design;
        this.skin = skin;
        this.decay = decay;
        this.minX = minX;
        this.minZ = minZ;
        this.floor = floor;
        this.turns = turns;
        this.walk = walk;
        Rand rand = Rand.at(seed, "design", minX, minZ);
        this.luck = rand.nextInt(1 << 20);
        this.dry = rand.chance(0.5) && !decay.intact && !lasting;
        double severity = rand.nextDouble() * (0.6 + 0.8 * decay.area(minX, minZ));
        this.ruined = severity > 1.02 - decay.collapse * 1.1 && !lasting;
        this.cutX = minX + (rand.chance(0.5) ? 0 : design.size);
        this.cutZ = minZ + (rand.chance(0.5) ? 0 : design.size);
        this.cutBase = 2 + design.top * rand.between(0, 0.5);
        this.cutSlope = rand.between(0.5, 2.2);
        this.palette = palette;
        this.rubble = palette != null && severity > decay.razed ? fall(rand) : null;
    }

    private Rubble fall(Rand rand) {
        int size = design.size;
        filled = new int[size * size];
        chests = new String[size * size];
        for (int i = 0; i < filled.length; i++) {
            for (int y = floor; y < floor - 1 + design.top; y++) {
                String drawn = drawn(minX + i % size, y, minZ + i / size);
                if (drawn != null && drawn.startsWith(Building.LOOT)) {
                    chests[i] = drawn;
                }
                filled[i] += drawn == null || drawn.equals("water") ? 0 : 1;
            }
        }
        weight = new double[filled.length];
        for (int i = 0; i < filled.length; i++) {
            int total = 0;
            for (int dx = -2; dx <= 2; dx++) {
                for (int dz = -2; dz <= 2; dz++) {
                    int x = i % size + dx;
                    int z = i / size + dz;
                    total += x < 0 || z < 0 || x >= size || z >= size ? 0 : filled[x + z * size];
                }
            }
            // Hedges and benches are not worth a heap
            weight[i] = Math.min(9, Math.max(0, total / 25.0 - 0.8) * 0.45);
        }
        // What was strongest is what still stands
        int[] order = new int[24];
        for (int i = 0; i < order.length; i++) {
            order[i] = rand.nextInt(filled.length);
        }
        int[][] places = Arrays.stream(order).boxed().sorted(Comparator.comparingInt(i -> -filled[i])).map(i -> new int[]{minX + i % size, minZ + i / size}).toArray(int[][]::new);
        int[][] middles = Arrays.stream(order).filter(i -> weight[i] > 1.4).mapToObj(i -> new int[]{minX + i % size, minZ + i / size}).limit(2).toArray(int[][]::new);
        return new Rubble(decay, rand, places, middles, design.top);
    }

    private String fallen(String drawn, int x, int y, int z, int layer) {
        int i = x - minX + (z - minZ) * design.size;
        int up = layer - 1;
        int heap = weight[i] <= 0 ? 0 : rubble.heap(x, z, weight[i]);
        String chest = chests[i];
        if (chest != null && up == Math.max(0, heap - 1)) {
            return chest;
        }
        boolean wall = drawn != null && Skin.wears(drawn);
        boolean small = weight[i] <= 0 && filled[i] <= 3;
        if (drawn != null && !(drawn.equals(AIR) && up < heap) && !drawn.startsWith(Building.LOOT) && !drawn.startsWith(Design.LIFE) && !drawn.contains("_door[") && !drawn.contains("_bed[") && !drawn.contains("lantern")
                && !drawn.equals("water") && (small && up < 3 || up < rubble.standing(x, z, wall)) && !isGone(drawn, x, y, z, layer)) {
            String block = skin.block(drawn);
            return wall ? decay.wear(block, x, y, z) : block;
        }
        return up < heap ? rubble.block(x, y, z, up, heap, palette, skin.block("wall"), skin.block("trim")) : AIR;
    }

    /** Turns the front towards the nearest street and puts the floor level with its pavement. */
    static Designed facingStreet(long seed, Design design, Skin skin, Decay decay, Palette palette, int minX, int minZ, LotMap lots, Ground ground) {
        double best = Double.MAX_VALUE;
        int turns = 0;
        int walk = 0;
        int floor = 0;
        double middle = ground.level(minX + design.size / 2.0, minZ + design.size / 2.0);
        for (int turn = 0; turn < 4; turn++) {
            int side = (turn + 2) % 4;
            int x = doorX(design, minX, turn);
            int z = doorZ(design, minZ, turn);
            int steps = 1;
            while (steps < LONGEST_WALK && !lots.isPavement(x + SIDES[side][0] * steps, z + SIDES[side][1] * steps)
                    && lots.roadAt(x + SIDES[side][0] * steps, z + SIDES[side][1] * steps) == null) {
                steps++;
            }
            int level = Math.ceilDiv(ground.halves(x + SIDES[side][0] * steps, z + SIDES[side][1] * steps) + 1, 2);
            // A front that is level with the middle of the plot needs the least digging
            double score = (steps == LONGEST_WALK ? 1000 : steps) + Math.abs(level - middle) * 2 + Rand.roll(seed, minX, turn, minZ);
            if (score < best) {
                best = score;
                turns = turn;
                walk = steps - 1;
                floor = level;
            }
        }
        return new Designed(seed, design, skin, decay, palette, minX, minZ, floor, turns, walk);
    }

    private static int doorX(Design design, int minX, int turns) {
        return minX + switch (turns) {
            case 0 -> design.entrance;
            case 1 -> 0;
            case 2 -> design.size - 1 - design.entrance;
            default -> design.size - 1;
        };
    }

    private static int doorZ(Design design, int minZ, int turns) {
        return minZ + switch (turns) {
            case 0 -> design.size - 1;
            case 1 -> design.entrance;
            case 2 -> 0;
            default -> design.size - 1 - design.entrance;
        };
    }

    /** The column at the edge of the plot where visitors come in. */
    int[] door() {
        return new int[]{doorX(design, minX, turns), doorZ(design, minZ, turns)};
    }

    /** The first column of the street in front of it. */
    int[] street() {
        int side = (turns + 2) % 4;
        return new int[]{doorX(design, minX, turns) + SIDES[side][0] * (walk + 1), doorZ(design, minZ, turns) + SIDES[side][1] * (walk + 1)};
    }

    @Override
    public int floor() {
        return floor;
    }

    @Override
    public int bottom() {
        return floor - 1 + design.bottom;
    }

    @Override
    public int[] plot() {
        return new int[]{minX, minZ, minX + design.size - 1, minZ + design.size - 1};
    }

    @Override
    public int top() {
        return floor - 1 + (rubble == null ? design.top : rubble.top(9));
    }

    @Override
    public boolean isRuined() {
        return ruined;
    }

    boolean covers(int x, int z) {
        return x >= minX && z >= minZ && x < minX + design.size && z < minZ + design.size;
    }

    /** All of the front, not only the way to the door. */
    @Override
    public boolean isPath(int x, int z) {
        int side = (turns + 2) % 4;
        int dx = SIDES[side][0];
        int dz = SIDES[side][1];
        int fromX = x - doorX(design, minX, turns);
        int fromZ = z - doorZ(design, minZ, turns);
        int step = fromX * dx + fromZ * dz;
        return step >= 1 && step <= walk && covers(x - dx * step, z - dz * step);
    }

    @Override
    public boolean isHeap() {
        return rubble != null;
    }

    @Override
    public boolean isWall(int x, int y, int z) {
        String drawn = y < floor ? null : drawn(x, y, z);
        return drawn != null && Skin.wears(drawn) && !blockAt(x, y, z).equals(AIR);
    }

    private String drawn(int x, int y, int z) {
        return design.at(x - minX, y - floor + 1, z - minZ, turns);
    }

    /** True if nothing was built on this spot, so that it is open ground. */
    boolean isOpen(int x, int z) {
        for (int y = floor; y < floor - 1 + design.top; y++) {
            if (drawn(x, y, z) != null) {
                return false;
            }
        }
        return true;
    }

    /** The block here in this city, {@code air} for empty space, or null if the ground should be left alone. */
    @Override
    public String blockAt(int x, int y, int z) {
        String drawn = drawn(x, y, z);
        int layer = y - floor + 1;
        if (rubble != null && layer > 0 && covers(x, z)) {
            return fallen(drawn, x, y, z, layer);
        }
        if (drawn == null) {
            return layer <= 0 ? null : AIR;
        }
        if (drawn.equals("water")) {
            return dry ? AIR : drawn;
        }
        if (layer > 0) {
            double limit = cutBase + cutSlope * Math.hypot(x - cutX, z - cutZ) + decay.patch(x, z) * 7 - 3;
            if (ruined && layer > limit) {
                double pile = 4.5 - Math.hypot(x - cutX, z - cutZ) * 0.3 + decay.patch(z, x) * 3;
                return layer <= pile ? decay.roll(x, y, z) < 0.5 ? skin.block("wall") : "gravel" : AIR;
            }
            if (isGone(drawn, x, y, z, layer)) {
                return AIR;
            }
        }
        if (decay.intact) {
            return restored(skin.block(drawn));
        }
        String block = skin.block(drawn);
        return Skin.wears(drawn) ? decay.wear(block, x, y, z) : block;
    }

    /** Puts one of the blocks from {@link #blockAt}, some of which stand for more than a block. */
    static void put(Canvas canvas, int x, int y, int z, String block) {
        if (block.startsWith(Building.LOOT)) {
            String table = Skin.nameOf(block);
            canvas.container(x, y, z, "chest" + block.substring(table.length()), table.substring(Building.LOOT.length()));
        } else if (block.startsWith(Design.LIFE)) {
            String[] who = block.substring(Design.LIFE.length()).split(":");
            canvas.set(x, y, z, AIR);
            canvas.life(x, y, z, who[0], who[1]);
        } else {
            canvas.place(x, y, z, block);
        }
    }

    private boolean isGone(String drawn, int x, int y, int z, int layer) {
        if (drawn.contains("glass")) {
            // Whole windows survive or break together
            double roll = Rand.roll(luck, Math.floorDiv(x, 2), layer / 4, Math.floorDiv(z, 2));
            return roll > decay.glass * 1.25 - decay.area(x, z) * 0.28 && decay.roll(x, y, z) > 0.06;
        }
        if (drawn.contains("_door[") && !decay.intact) {
            int lower = drawn.contains("half=upper") ? y - 1 : y;
            return Rand.roll(luck, x, lower, z) < (decay.damage == Mood.DESERTED ? 0.15 : decay.damage == Mood.WEATHERED ? 0.4 : 0.6);
        }
        if (drawn.equals("floor") || drawn.equals("flat_roof")) {
            boolean hole = decay.patch(x + layer * 31, z - layer * 17) < decay.holes * 0.8;
            return hole && layer > 1 && isBare(x, y + 1, z) && isBare(x, y - 1, z);
        }
        if (drawn.startsWith("roof")) {
            return decay.patch(x * 1.3 + 40, z * 1.3) < decay.holes * 0.75 && isBare(x, y + 1, z) && isBare(x, y - 1, z);
        }
        return false;
    }

    /** The designs show long abandoned places. This takes back what only time did to them. */
    private static String restored(String block) {
        String name = Skin.nameOf(block);
        return switch (name) {
            case "cobweb", "moss_carpet", "leaf_litter" -> AIR;
            case "redstone_lamp" -> "redstone_lamp[lit=true]";
            default -> name.endsWith("copper_bulb") ? name + "[lit=true]"
                    : block.startsWith("mossy_") ? block.substring("mossy_".length()) : block;
        };
    }

    /** True if nothing here would be left hanging in the air. */
    private boolean isBare(int x, int y, int z) {
        String drawn = drawn(x, y, z);
        return drawn == null || Skin.wears(drawn);
    }
}
