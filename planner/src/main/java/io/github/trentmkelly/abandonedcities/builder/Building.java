package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.CityPlan.District;
import io.github.trentmkelly.abandonedcities.planner.Identity;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.Lot.Use;
import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static io.github.trentmkelly.abandonedcities.builder.Decay.AIR;

/**
 * One building, as a pure function from position to block. Chunks can therefore ask for any part of it in any order,
 * and neighbours can ask whether there is a wall to grow vines on.
 *
 * <p>Shapes are described by depth: how many blocks a column is from the nearest edge of the footprint. That works for
 * any outline, however crooked the street in front of it.
 */
final class Building implements Structure {

    /** Marks a container; what follows is the name of its loot table. */
    static final String LOOT = "loot:";

    private static final int MARGIN = 2;
    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    private static final String[] NAMES = {"north", "east", "south", "west"};
    private static final String[] SHOP_COLOURS = {"red", "blue", "green", "yellow", "orange", "cyan", "purple", "white", "lime"};
    static final List<List<String>> IMPORTED = List.of(List.of("bricks", "smooth_stone"), List.of("orange_terracotta", "terracotta"),
            List.of("cyan_terracotta", "light_gray_concrete"), List.of("polished_deepslate", "smooth_stone"),
            List.of("yellow_terracotta", "smooth_sandstone"), List.of("light_blue_terracotta", "white_concrete"),
            List.of("mud_bricks", "stripped_dark_oak_log"), List.of("dark_prismarine", "smooth_stone"));
    private static final int COURTYARD = 6;
    private static final int LONGEST_WALK = 14;

    private enum Front { PUNCHED, PAIRED, RIBBON, CURTAIN, GRAND, SHED }

    private enum Facing { ALONG_X, ALONG_Z, SLANTED, CORNER }

    private enum Roof { FLAT, GABLE, HIP }

    final Lot lot;
    final int floor;
    /** The column just outside the front door, and how far it is from there to the street. */
    final int stepX;
    final int stepZ;
    final int walk;
    final int doorSide;

    private final Palette palette;
    private final Decay decay;
    private final int minX;
    private final int minZ;
    private final int width;
    private final int length;
    private final int[] depth;
    private final int deepest;
    /** For each column, the {@link Facing} of a wall there and its position along that wall. */
    private final byte[] facing;
    private final int[] along;

    private final int storeys;
    private final int[] base;
    private final int[] inset;
    private final boolean courtyard;
    private final boolean arcade;
    private final boolean stilts;
    private final boolean shop;
    private final boolean rooms;
    private final Front front;
    private final Roof roof;
    private final int[] box;
    private final boolean ridgeAlongX;
    private final int roofCap;
    private final String main;
    private final String trim;
    private final String glass;
    private final String shopColour;
    private final int phase;
    private final int bay;
    private final int roomSize;
    private final int roomShift;

    private final int doorX;
    private final int doorZ;

    /** Out in the country, most people built with planks and a pot of paint. */
    private static List<List<String>> boards(String wood) {
        return List.of(List.of(wood + "_planks", "stripped_" + wood + "_log"), List.of("white_concrete", wood + "_planks"),
                List.of("birch_planks", "stripped_" + wood + "_log"), List.of("light_blue_terracotta", "white_concrete"), List.of("spruce_planks", "white_concrete"));
    }

    /** The stairwell: two lanes wide. Zero length means there was only space for a ladder. */
    private int coreX;
    private int coreZ;
    private int coreLength;
    private boolean coreAlongX;
    private int ladderSide = -1;

    private final boolean ruined;
    /** Null unless it came down altogether. */
    private final Rubble rubble;
    private final double cutBase;
    private final double cutSlope;
    private final int cutX;
    private final int cutZ;

    Building(long seed, LotMap lots, Lot lot, Ground ground, Palette palette, Decay decay, Identity identity) {
        this.lot = lot;
        this.palette = palette;
        this.decay = decay;
        Rand rand = Rand.at(seed, "building", lot.minX(), lot.minZ());
        this.minX = lot.minX() - MARGIN;
        this.minZ = lot.minZ() - MARGIN;
        this.width = lot.maxX() - lot.minX() + 1 + MARGIN * 2;
        this.length = lot.maxZ() - lot.minZ() + 1 + MARGIN * 2;
        this.depth = depths(lots, lot);
        int most = 0;
        for (int d : depth) {
            most = Math.max(most, d);
        }
        this.deepest = most;
        this.facing = new byte[depth.length];
        this.along = new int[depth.length];
        for (int i = 0; i < depth.length; i++) {
            if (depth[i] > 0) {
                face(i);
            }
        }

        Use use = lot.use();
        boolean tower = use == Use.OFFICES && lot.storeys() > 6;
        boolean grandCity = identity.has("grand_facades");
        this.shop = use == Use.SHOP || use == Use.OFFICES || use == Use.APARTMENTS && rand.chance(0.45);
        this.stilts = identity.has("stilts") && (use == Use.HOUSE || use == Use.ROW_HOUSE && rand.chance(0.4));
        this.arcade = !stilts && identity.has("arcades") && deepest >= 6 && use != Use.HOUSE && use != Use.WAREHOUSE
                && use != Use.LANDMARK && rand.chance(0.75);
        this.courtyard = deepest >= COURTYARD + 3 && !tower && use != Use.WAREHOUSE
                && rand.chance(identity.has("courtyards") ? 0.9 : use == Use.APARTMENTS ? 0.6 : 0.2);
        this.rooms = use != Use.WAREHOUSE && (use != Use.OFFICES || rand.chance(0.5));
        this.front = front(rand, tower, grandCity || use == Use.LANDMARK, identity);
        this.bay = switch (front) {
            case PUNCHED -> 3 + rand.nextInt(2);
            case RIBBON -> 6 + rand.nextInt(3);
            case CURTAIN -> 3 + rand.nextInt(3);
            default -> 5;
        };
        this.phase = rand.nextInt(bay);
        this.roomSize = 6 + rand.nextInt(3);
        this.roomShift = rand.nextInt(roomSize);
        // Every city has some outsiders, built with money and materials from elsewhere
        boolean boards = identity.quirk().id().equals("ordinary") && rand.chance(0.6);
        List<List<String>> choices = boards ? boards(palette.wood()) : rand.chance(0.16) ? palette.imports() : tower ? palette.towers() : palette.walls();
        List<String> walls = choices.get(rand.nextInt(choices.size()));
        this.main = walls.getFirst();
        this.trim = walls.getLast();
        this.glass = tower ? pick(rand, "light_gray_stained_glass", "cyan_stained_glass", "light_blue_stained_glass",
                "gray_stained_glass", "blue_stained_glass") : "glass";
        this.shopColour = SHOP_COLOURS[rand.nextInt(SHOP_COLOURS.length)];

        int[] door = findDoor(lots);
        this.doorX = door[0];
        this.doorZ = door[1];
        this.doorSide = door[2];
        this.stepX = doorX + SIDES[doorSide][0];
        this.stepZ = doorZ + SIDES[doorSide][1];
        this.walk = door[3];
        int streetX = doorX + SIDES[doorSide][0] * walk;
        int streetZ = doorZ + SIDES[doorSide][1] * walk;
        // Level with the pavement outside, which is half a block above the road. Gardens rise to meet the house.
        int halves = walk > 3 ? ground.halves(stepX, stepZ) : ground.halves(streetX, streetZ) + 1;
        this.floor = Math.ceilDiv(halves, 2);

        this.storeys = lot.storeys() + (stilts ? 1 : 0);
        this.base = new int[storeys + 1];
        this.inset = new int[storeys + 1];
        base[0] = floor;
        for (int i = 0; i < storeys; i++) {
            int height = use == Use.WAREHOUSE ? 6 : i == 0 && (shop || use == Use.LANDMARK) ? 5 : 4;
            base[i + 1] = base[i] + height;
            inset[i] = arcade && i == 0 ? 2 : 0;
        }
        if (tower) {
            setBack(rand);
        }

        double fill = lot.area() <= 0 ? 0 : count() / (double) Math.max(1, box()[4]);
        boolean pitched = use != Use.LANDMARK && use != Use.OFFICES && use != Use.WAREHOUSE && !courtyard && deepest < 13
                && rand.chance(identity.has("steep_gables") || identity.has("terraced_rows") ? 0.95
                : identity.has("courtyards") || identity.has("glass_towers") ? 0.08 : lot.district() == District.SUBURB ? 0.85 : 0.45);
        this.roof = !pitched ? Roof.FLAT : fill > 0.93 ? Roof.GABLE : Roof.HIP;
        this.box = box();
        this.ridgeAlongX = box[2] - box[0] >= box[3] - box[1];
        this.roofCap = identity.has("steep_gables") ? 8 : 5;

        placeStairs(rand);

        double severity = rand.nextDouble() * (0.6 + 0.8 * decay.area(lot.minX(), lot.minZ()));
        this.ruined = severity > 1.02 - decay.collapse * 1.1 && storeys > 0;
        this.cutX = rand.chance(0.5) ? lot.minX() : lot.maxX();
        this.cutZ = rand.chance(0.5) ? lot.minZ() : lot.maxZ();
        this.cutBase = floor + 1 + (base[storeys] - floor) * rand.between(0, 0.55);
        this.cutSlope = rand.between(0.5, 2.2);
        this.rubble = severity > decay.razed && storeys > 0 ? new Rubble(decay, rand, corners(rand), middles(rand), base[storeys] - floor) : null;
    }

    /** Where a piece of a fallen building may still stand: the corners of its plot first. */
    private int[][] corners(Rand rand) {
        int[][] all = {{box[0], box[1]}, {box[2], box[1]}, {box[0], box[3]}, {box[2], box[3]}};
        for (int i = all.length; i > 1; i--) {
            int other = rand.nextInt(i);
            int[] swap = all[i - 1];
            all[i - 1] = all[other];
            all[other] = swap;
        }
        return all;
    }

    private int[][] middles(Rand rand) {
        List<int[]> found = new ArrayList<>();
        for (int tries = 0; tries < 12 && found.size() < 2; tries++) {
            int x = box[0] + rand.nextInt(box[2] - box[0] + 1);
            int z = box[1] + rand.nextInt(box[3] - box[1] + 1);
            if (depthAt(x, z) > 2) {
                found.add(new int[]{x, z});
            }
        }
        return found.toArray(new int[0][]);
    }

    /** How deep the rubble would be here if it were spread evenly: less towards the edges, more where more came down. */
    private double spread(int d) {
        double most = Math.min(9, 0.9 + (base[storeys] - floor) * 0.13);
        return most * Math.min(1, (d + 1) / (most + 1));
    }

    private String fallen(int x, int y, int z, int d) {
        int layer = y - floor;
        int heap = courtyard && d > COURTYARD + 1 ? rubble.heap(x, z, 0.8) : rubble.heap(x, z, spread(d));
        boolean wall = d == 1 || courtyard && d == COURTYARD;
        if (layer < rubble.standing(x, z, wall)) {
            int storey = storeyAt(y);
            String block = storey >= storeys ? roofBlock(x, y, z, d) : storeyBlock(x, y, z, d, storey);
            // Only what carries itself, and not the lower half of a door. Rubble fills the windows
            if (block != null && !(block.equals(AIR) && layer < heap) && !block.contains("_door[") && !block.contains("lantern")) {
                return block;
            }
        }
        if (layer >= heap) {
            return AIR;
        }
        // Whatever was in a room upstairs is in here somewhere
        if (d > 1 && layer < storeys && layer < heap - 1 && decay.roll(x, base[layer], z) < 0.007) {
            return LOOT + lootTable();
        }
        return rubble.block(x, y, z, layer, heap, palette, main, trim);
    }

    private Front front(Rand rand, boolean tower, boolean grand, Identity identity) {
        if (lot.use() == Use.WAREHOUSE) {
            return Front.SHED;
        }
        double roll = rand.nextDouble();
        if (tower) {
            double curtain = identity.has("glass_towers") ? 0.8 : identity.has("concrete") ? 0.4 : 0.25;
            return roll < curtain ? Front.CURTAIN : roll < curtain + 0.3 ? Front.RIBBON : roll < 0.8 ? Front.PAIRED : Front.GRAND;
        }
        if (grand && roll < 0.8) {
            return Front.GRAND;
        }
        return roll < 0.6 ? Front.PUNCHED : Front.PAIRED;
    }

    /** Tall buildings step back as they rise, as far as the plot allows. */
    private void setBack(Rand rand) {
        int room = deepest - 5;
        int steps = Math.min(room / 2, storeys / 9);
        if (steps <= 0 || rand.chance(0.25)) {
            return;
        }
        int storey = 0;
        for (int step = 1; step <= steps; step++) {
            storey += Math.max(3, (int) ((storeys - storey) * rand.between(0.3, 0.6)));
            for (int i = storey; i <= storeys; i++) {
                inset[i] = step * 2;
            }
        }
    }

    // ---- Shape

    private int[] depths(LotMap lots, Lot lot) {
        int[] result = new int[width * length];
        for (int i = 0; i < result.length; i++) {
            int x = minX + i % width;
            int z = minZ + i / width;
            result[i] = lots.isBuilt(x, z) && lots.lotAt(x, z) == lot ? 999 : 0;
        }
        for (int i = 0; i < result.length; i++) {
            result[i] = Math.min(result[i], 1 + Math.min(Math.min(at(result, i, -1, 0), at(result, i, 0, -1)),
                    Math.min(at(result, i, -1, -1), at(result, i, 1, -1))));
        }
        for (int i = result.length - 1; i >= 0; i--) {
            result[i] = Math.min(result[i], 1 + Math.min(Math.min(at(result, i, 1, 0), at(result, i, 0, 1)),
                    Math.min(at(result, i, 1, 1), at(result, i, -1, 1))));
        }
        return result;
    }

    private int at(int[] field, int i, int dx, int dz) {
        int x = i % width + dx;
        int z = i / width + dz;
        return x < 0 || z < 0 || x >= width || z >= length ? 0 : field[x + z * width];
    }

    int depthAt(int x, int z) {
        int cx = x - minX;
        int cz = z - minZ;
        return cx < 0 || cz < 0 || cx >= width || cz >= length ? 0 : depth[cx + cz * width];
    }

    /** True where somebody can stand on the ground floor, apart from furniture. */
    boolean isOpen(int x, int z) {
        String low = depthAt(x, z) < 2 ? null : blockAt(x, floor, z);
        return low != null && !low.endsWith("_terracotta") && !low.equals("light_gray_concrete") && !low.contains("_stairs") && !low.contains("_log")
                && !low.contains("ladder") && !low.contains("_door") && !inCore(x, z, 0);
    }

    /** Every open column, as x and z, that can be walked to from the front door without going upstairs. */
    Set<List<Integer>> hallways() {
        Set<List<Integer>> seen = new HashSet<>();
        Deque<List<Integer>> open = new ArrayDeque<>(List.of(List.of(doorX - SIDES[doorSide][0], doorZ - SIDES[doorSide][1])));
        while (!open.isEmpty()) {
            List<Integer> at = open.poll();
            int x = at.getFirst();
            int z = at.getLast();
            if (depthAt(x, z) > 0 && AIR.equals(blockAt(x, floor, z)) && AIR.equals(blockAt(x, floor + 1, z)) && seen.add(at)) {
                for (int[] side : SIDES) {
                    open.add(List.of(x + side[0], z + side[1]));
                }
            }
        }
        return seen;
    }

    /** Like {@link #isOpen}, but not where something would block the way in or the stairs. */
    boolean isRoomFor(int x, int z) {
        return isOpen(x, z) && !inCore(x, z, 1) && Math.abs(x - doorX) + Math.abs(z - doorZ) > 3
                && Math.floorMod(x + roomShift, roomSize) != 3 && Math.floorMod(z + roomShift * 2, roomSize) != 3;
    }

    private int count() {
        int total = 0;
        for (int d : depth) {
            total += d > 0 ? 1 : 0;
        }
        return total;
    }

    /** The footprint's bounds, then its area. */
    private int[] box() {
        int[] box = {Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MIN_VALUE, Integer.MIN_VALUE, 0};
        for (int i = 0; i < depth.length; i++) {
            if (depth[i] > 0) {
                box[0] = Math.min(box[0], minX + i % width);
                box[1] = Math.min(box[1], minZ + i / width);
                box[2] = Math.max(box[2], minX + i % width);
                box[3] = Math.max(box[3], minZ + i / width);
            }
        }
        box[4] = (box[2] - box[0] + 1) * (box[3] - box[1] + 1);
        return box;
    }

    /** The wall nearest the street, preferably in the middle of a straight stretch. */
    private int[] findDoor(LotMap lots) {
        int[] box = box();
        double middleX = (box[0] + box[2]) / 2.0;
        double middleZ = (box[1] + box[3]) / 2.0;
        int[] best = {(int) middleX, box[1], 0, 1};
        double bestScore = Double.MAX_VALUE;
        for (int i = 0; i < depth.length; i++) {
            if (depth[i] != 1) {
                continue;
            }
            int x = minX + i % width;
            int z = minZ + i / width;
            for (int side = 0; side < 4; side++) {
                int dx = SIDES[side][0];
                int dz = SIDES[side][1];
                if (depthAt(x + dx, z + dz) > 0 || depthAt(x - dx, z - dz) < 1) {
                    continue;
                }
                int walk = 1;
                while (walk <= LONGEST_WALK && !lots.isPavement(x + dx * walk, z + dz * walk)
                        && lots.roadAt(x + dx * walk, z + dz * walk) == null) {
                    walk = lots.isBuilt(x + dx * walk, z + dz * walk) ? LONGEST_WALK + 1 : walk + 1;
                }
                boolean straight = depthAt(x + dz, z + dx) == 1 && depthAt(x - dz, z - dx) == 1
                        && depthAt(x + dz + dx, z + dx + dz) == 0 && depthAt(x - dz + dx, z - dx + dz) == 0
                        && depthAt(x - dx, z - dz) >= 2;
                double score = walk * 4 + Math.hypot(x - middleX, z - middleZ) + (straight ? 0 : 60)
                        + (walk > LONGEST_WALK ? 500 : 0);
                if (score < bestScore) {
                    bestScore = score;
                    best = new int[]{x, z, side, Math.min(walk, LONGEST_WALK)};
                }
            }
        }
        return best;
    }

    /** Finds space for stairs that every storey has, or failing that, a wall to fix a ladder to. */
    private void placeStairs(Rand rand) {
        int tallest = 0;
        for (int i = 0; i < storeys; i++) {
            tallest = Math.max(tallest, base[i + 1] - base[i]);
        }
        int least = 2 + inset[Math.max(0, storeys - 1)] + (arcade ? 2 : 0);
        int runLength = tallest + 2;
        double bestScore = Double.MAX_VALUE;
        for (int along = 0; along < 2; along++) {
            int w = along == 0 ? runLength : 2;
            int l = along == 0 ? 2 : runLength;
            for (int z = lot.minZ(); z + l - 1 <= lot.maxZ(); z++) {
                for (int x = lot.minX(); x + w - 1 <= lot.maxX(); x++) {
                    double score = Math.hypot(x + w / 2.0 - doorX, z + l / 2.0 - doorZ) + Rand.roll(phase, x, along, z);
                    if (score < bestScore && fits(x, z, w, l, least)) {
                        bestScore = score;
                        coreX = x;
                        coreZ = z;
                        coreLength = runLength;
                        coreAlongX = along == 0;
                    }
                }
            }
        }
        if (coreLength > 0) {
            return;
        }
        for (int i = 0; i < depth.length; i++) {
            int x = minX + i % width;
            int z = minZ + i / width;
            for (int side = 0; side < 4 && depth[i] == least && !inDoorway(x, z); side++) {
                double score = -Math.hypot(x - doorX, z - doorZ);
                if (score < bestScore && depthAt(x + SIDES[side][0], z + SIDES[side][1]) == least - 1) {
                    bestScore = score;
                    coreX = x;
                    coreZ = z;
                    ladderSide = side;
                }
            }
        }
    }

    private boolean fits(int x0, int z0, int w, int l, int least) {
        for (int z = z0; z < z0 + l; z++) {
            for (int x = x0; x < x0 + w; x++) {
                int d = depthAt(x, z);
                if (d < least || courtyard && d >= COURTYARD || inDoorway(x, z)) {
                    return false;
                }
            }
        }
        return true;
    }

    // ---- Blocks

    /** The first y above everything this building could place. */
    @Override
    public int top() {
        int whole = base[storeys] + (roof == Roof.FLAT ? 6 : roofCap + 4);
        return rubble == null ? whole : Math.min(whole, floor + rubble.top(spread(deepest)));
    }

    @Override
    public boolean isRuined() {
        return ruined;
    }

    int storeys() {
        return storeys;
    }

    /** True if one of these positions, given as x, feet in half blocks and z, stands on this storey's floor. */
    boolean stands(int x, int feet, int z, int storey) {
        return depthAt(x, z) > 1 + inset[storey] && feet == base[storey] * 2;
    }

    int minX() {
        return minX;
    }

    int minZ() {
        return minZ;
    }

    int floorOf(int storey) {
        return base[storey];
    }

    String foundation() {
        return palette.foundation();
    }

    @Override
    public int floor() {
        return floor;
    }

    @Override
    public boolean isPath(int x, int z) {
        int dx = SIDES[doorSide][0];
        int dz = SIDES[doorSide][1];
        int step = (x - stepX) * dx + (z - stepZ) * dz;
        return step >= 0 && step < walk && (x - stepX) * dz + (z - stepZ) * dx == 0;
    }

    @Override
    public boolean isHeap() {
        return rubble != null;
    }

    @Override
    public boolean isWall(int x, int y, int z) {
        String block = y < floor ? null : blockAt(x, y, z);
        return block != null && !block.equals(AIR) && !block.contains("[") && !block.contains("glass");
    }

    @Override
    public int bottom() {
        return floor - 1;
    }

    @Override
    public int[] plot() {
        return new int[]{lot.minX(), lot.minZ(), lot.maxX(), lot.maxZ()};
    }

    /** The block here from the ground floor's boards upwards, or null where the building has no say. */
    @Override
    public String blockAt(int x, int y, int z) {
        int d = depthAt(x, z);
        if (d <= 0 || y < floor - 1) {
            return null;
        }
        if (y == floor - 1 && d == 1 && !arcade && !stilts) {
            return palette.foundation();
        }
        if (y == floor - 1) {
            return courtyard && d > COURTYARD ? "grass_block" : arcade && d <= 2 || stilts ? palette.paving().getFirst()
                    : decay.wear(lot.use() == Use.WAREHOUSE ? "smooth_stone" : palette.floor(), x, y, z);
        }
        if (rubble != null) {
            return fallen(x, y, z, d);
        }
        if (ruined && y > cutBase + cutSlope * Math.hypot(x - cutX, z - cutZ) + decay.patch(x, z) * 7 - 3) {
            double pile = 4.5 - Math.hypot(x - cutX, z - cutZ) * 0.3 + decay.patch(z, x) * 3;
            return y < floor + pile ? decay.roll(x, y, z) < 0.5 ? main : "gravel" : AIR;
        }
        int storey = storeyAt(y);
        String block = storey >= storeys ? roofBlock(x, y, z, d) : storeyBlock(x, y, z, d, storey);
        return block == null ? AIR : block;
    }

    private int storeyAt(int y) {
        int storey = 0;
        while (storey < storeys && y >= base[storey + 1]) {
            storey++;
        }
        return storey;
    }

    private String storeyBlock(int x, int y, int z, int d, int storey) {
        int height = base[storey + 1] - base[storey];
        int rel = y - base[storey];
        boolean ceiling = rel == height - 1;
        int e = d - inset[storey];
        if (courtyard && d > COURTYARD) {
            return null;
        }
        if (storey == 0 && rel < 2 && inDoorway(x, z)) {
            return isDoor(x, z) ? palette.wood() + "_door[facing=" + NAMES[(doorSide + 2) % 4] + (rel == 0 ? "]" : ",half=upper]") : null;
        }
        if (stilts && storey == 0 && !ceiling) {
            boolean post = d == 1 && (corner(x, z) || Math.floorMod(along(x, z), 4) == 0);
            return post ? "stripped_" + palette.wood() + "_log" : inCore(x, z, 0) ? stairs(x, z, storey, rel, height) : null;
        }
        if (e <= 0) {
            if (storey == 0 && arcade) {
                boolean pillar = d == 1 && (corner(x, z) || Math.floorMod(along(x, z), 4) == 0);
                return ceiling ? decay.wear(main, x, y, z) : pillar ? decay.wear(trim, x, y, z) : null;
            }
            // A terrace left by a setback, with a parapet around it
            return rel == 0 && d - inset[storey - 1] == 1 ? decay.wear(trim, x, y, z) : null;
        }
        if (inCore(x, z, 0)) {
            boolean last = storey == storeys - 1;
            if (!last || roof == Roof.FLAT) {
                String step = stairs(x, z, storey, rel, height);
                if (step != null) {
                    return step;
                }
            }
        }
        boolean wall = e == 1 || courtyard && d == COURTYARD;
        if (ceiling) {
            if (wall) {
                return decay.wear(front == Front.GRAND || front == Front.PAIRED ? trim : main, x, y, z);
            }
            boolean open = storey + 1 < storeys && d > inset[storey + 1];
            if (open && decay.patch(x + storey * 31, z - storey * 17) < decay.holes * 0.8) {
                return null;
            }
            return decay.wear(open ? palette.floor() : palette.flatRoof(), x, y, z);
        }
        return wall ? wallBlock(x, y, z, d, storey, rel, height) : inside(x, y, z, d, storey, rel);
    }

    /** True along the way in, which may have to pass more than one block of a slanted wall or an arcade. */
    private boolean inDoorway(int x, int z) {
        int inwards = (doorX - x) * SIDES[doorSide][0] + (doorZ - z) * SIDES[doorSide][1];
        int aside = (doorX - x) * SIDES[doorSide][1] + (doorZ - z) * SIDES[doorSide][0];
        return !stilts && aside == 0 && inwards >= 0 && inwards <= (arcade ? 4 : 2);
    }

    /** True where an intact building still has its front door, which only fits in a straight piece of wall. */
    private boolean isDoor(int x, int z) {
        int shift = arcade ? 2 : 0;
        int dx = SIDES[doorSide][0];
        int dz = SIDES[doorSide][1];
        return decay.damage <= Mood.DESERTED && lot.use() != Use.WAREHOUSE && x == doorX - dx * shift && z == doorZ - dz * shift
                && depthAt(x, z) == shift + 1 && depthAt(x + dz, z + dx) == shift + 1 && depthAt(x - dz, z - dx) == shift + 1;
    }

    private String wallBlock(int x, int y, int z, int d, int storey, int rel, int height) {
        int doorShift = arcade ? 2 : 0;
        int fromDoor = Math.abs(x - doorX + SIDES[doorSide][0] * doorShift) + Math.abs(z - doorZ + SIDES[doorSide][1] * doorShift);
        boolean inner = courtyard && d == COURTYARD;
        boolean hasDoor = storey == (stilts ? 1 : 0) && !stilts;
        if (hasDoor && !inner && rel <= 2) {
            boolean wide = shop || lot.use() == Use.WAREHOUSE || lot.use() == Use.LANDMARK;
            if (fromDoor <= (wide ? 1 : 0)) {
                if (rel < 2 && isDoor(doorX - SIDES[doorSide][0] * doorShift, doorZ - SIDES[doorSide][1] * doorShift)) {
                    return doorSide % 2 == 0 ? "glass_pane[east=true,west=true]" : "glass_pane[north=true,south=true]";
                }
                return rel < 2 || lot.use() == Use.WAREHOUSE ? null : trim;
            }
            if (fromDoor <= (wide ? 2 : 1)) {
                return decay.wear(trim, x, y, z);
            }
        }
        if (inner && storey == 0 && rel < 2 && Math.floorMod(along(x, z), 9) == 4) {
            return null;
        }
        if (corner(x, z)) {
            return decay.wear(trim, x, y, z);
        }
        if (ladderSide >= 0 && x == coreX + SIDES[ladderSide][0] && z == coreZ + SIDES[ladderSide][1]) {
            return main;
        }
        int u = Math.floorMod(along(x, z) + phase, bay);
        boolean shopFront = shop && storey == 0 && !inner;
        if (shopFront) {
            if (rel == height - 2) {
                return shopColour + (lot.use() == Use.OFFICES ? "_concrete" : "_terracotta");
            }
            return u == 0 || rel == 0 && lot.use() != Use.OFFICES ? decay.wear(trim, x, y, z) : window(x, y, z, storey, false);
        }
        boolean opening = switch (front) {
            case PUNCHED -> u == 1 && (rel == 1 || rel == 2);
            case PAIRED -> (u == 1 || u == 2) && (rel == 1 || rel == 2);
            case RIBBON -> u != 0 && (rel == 1 || rel == 2);
            case CURTAIN -> u != 0;
            case GRAND -> (u == 2 || u == 3) && rel <= 2;
            case SHED -> (u == 1 || u == 2) && rel == height - 2;
        };
        if (opening) {
            return window(x, y, z, storey, front == Front.PUNCHED || front == Front.PAIRED || front == Front.GRAND);
        }
        boolean pilaster = u == 0 && (front == Front.GRAND || front == Front.CURTAIN || front == Front.SHED);
        return decay.wear(pilaster ? trim : main, x, y, z);
    }

    /** Whole panes survive or break together, so the roll is per window rather than per block. */
    private String window(int x, int y, int z, int storey, boolean pane) {
        double roll = Rand.roll(phase + storey * 31L, x / 2, storey, z / 2);
        double bad = decay.area(x, z) * 0.7;
        if (storey < 2 && decay.roll(x / 3, storey, z / 3) < decay.boards) {
            return palette.wood() + "_planks";
        }
        if (roll > decay.glass * 1.25 - bad * 0.4 && decay.roll(x, y, z) > 0.06) {
            return null;
        }
        if (!pane || facing(x, z) == Facing.SLANTED) {
            return glass;
        }
        return facing(x, z) == Facing.ALONG_X ? "glass_pane[east=true,west=true]" : "glass_pane[north=true,south=true]";
    }

    private String stairs(int x, int z, int storey, int rel, int height) {
        if (ladderSide >= 0) {
            return "ladder[facing=" + NAMES[(ladderSide + 2) % 4] + "]";
        }
        int lane = coreAlongX ? z - coreZ : x - coreX;
        int position = coreAlongX ? x - coreX : z - coreZ;
        boolean back = storey % 2 == 1;
        if (lane != (back ? 1 : 0)) {
            return null;
        }
        // Counted from the bottom of this flight; it climbs one block per step from step 1
        int step = back ? coreLength - 1 - position : position;
        if (step < 1 || step > height) {
            return null;
        }
        if (rel == step - 1) {
            int side = coreAlongX ? back ? 3 : 1 : back ? 0 : 2;
            return (lot.use() == Use.OFFICES ? "smooth_quartz" : palette.wood()) + "_stairs[facing=" + NAMES[side] + "]";
        }
        return rel > step - 1 || rel < step - 2 ? AIR : palette.floor();
    }

    private boolean inCore(int x, int z, int around) {
        int w = ladderSide >= 0 ? 1 : coreAlongX ? coreLength : 2;
        int l = ladderSide >= 0 ? 1 : coreAlongX ? 2 : coreLength;
        return (coreLength > 0 || ladderSide >= 0) && x >= coreX - around && z >= coreZ - around
                && x < coreX + w + around && z < coreZ + l + around;
    }

    // ---- Rooms

    /** True if a lamp under this ceiling would still burn. */
    private boolean isLit(int x, int y, int z) {
        return decay.intact || decay.lights > 0.1 && decay.roll(x, y, z) < decay.lights * 0.5;
    }

    /** Whether the doorway here lies inside the building and leads from one room to another. Without one there is no wall either. */
    private boolean isPassable(int x, int z, int dx, int dz, int storey) {
        for (int step = -1; step <= 1; step++) {
            int d = depthAt(x + dx * step, z + dz * step);
            if (d <= 1 + inset[storey] || courtyard && d >= COURTYARD) {
                return false;
            }
        }
        return true;
    }

    private String inside(int x, int y, int z, int d, int storey, int rel) {
        int alongX = Math.floorMod(x + roomShift, roomSize);
        int alongZ = Math.floorMod(z + roomShift * 2, roomSize);
        boolean partition = rooms && (alongX == 0 && isPassable(x, z - alongZ + 3, 1, 0, storey) || alongZ == 0 && isPassable(x - alongX + 3, z, 0, 1, storey))
                && !inCore(x, z, 1) && !(shop && storey == 0);
        int fromDoor = Math.abs(x - doorX) + Math.abs(z - doorZ);
        if (partition && !(storey == 0 && fromDoor <= 3)) {
            boolean doorway = (alongX == 3 || alongZ == 3) && rel < 2;
            boolean fallen = decay.patch(x - storey * 13, z + storey * 29) < (decay.damage == Mood.DESERTED ? 0.05 : 0.2) + decay.holes * 0.5;
            return doorway || fallen ? null : lot.use() == Use.OFFICES ? "light_gray_concrete" : "white_terracotta";
        }
        if (isLit(x, y, z) && rel == base[storey + 1] - base[storey] - 2 && alongX == roomSize / 2 && alongZ == roomSize / 2 && !inCore(x, z, 1)) {
            String ceiling = decay.intact ? null : blockAt(x, y + 1, z);
            return decay.intact || ceiling != null && Decay.isFloor(ceiling) ? "lantern[hanging=true]" : null;
        }
        if (rel != 0 && rel != 1 || inCore(x, z, 1) || storey == 0 && fromDoor <= 3) {
            return rel == 2 && !decay.intact && decay.roll(x, y, z) < 0.012 ? "cobweb" : null;
        }
        boolean edge = d - inset[storey] == 2 || rooms && (alongX == 1 || alongZ == 1 || alongX == roomSize - 1 || alongZ == roomSize - 1);
        boolean doorway = alongX == 3 || alongZ == 3;
        double roll = decay.roll(x, base[storey], z);
        if (!edge || doorway) {
            return decay.intact ? null : rel == 0 && roll < 0.02 ? palette.wood() + "_slab" : rel == 0 && roll > 0.975 ? "gravel" : null;
        }
        return furniture(roll, rel);
    }

    private String furniture(double roll, int rel) {
        String wood = palette.wood();
        if (roll < 0.012) {
            return rel == 0 ? LOOT + lootTable() : null;
        }
        if (rel == 1) {
            // Only what stands on something tall enough
            boolean shelves = roll >= 0.05 && roll < 0.10;
            return shelves ? lot.use() == Use.WAREHOUSE ? "barrel" : "bookshelf" : roll >= 0.10 && roll < 0.12 ? decay.intact ? "potted_fern" : "flower_pot" : null;
        }
        return switch (lot.use()) {
            case WAREHOUSE -> roll < 0.10 ? "barrel" : roll < 0.14 ? "hay_block" : roll < 0.17 ? "iron_block" : null;
            case OFFICES -> roll < 0.10 ? "bookshelf" : roll < 0.20 ? "smooth_stone_slab[type=top]" : roll < 0.23 ? "cauldron" : null;
            case SHOP -> roll < 0.10 ? "bookshelf" : roll < 0.22 ? "barrel" : roll < 0.27 ? "composter" : null;
            default -> roll < 0.10 ? "bookshelf" : roll < 0.12 ? wood + "_planks" : roll < 0.15 ? "crafting_table" : roll < 0.18 ? "furnace"
                    : roll < 0.21 ? "cauldron" : roll < 0.25 ? wood + "_slab[type=top]" : null;
        };
    }

    private String lootTable() {
        return switch (lot.use()) {
            case WAREHOUSE -> "warehouse";
            case OFFICES, LANDMARK -> "office";
            case SHOP -> "shop";
            default -> "home";
        };
    }

    // ---- Roofs

    private String roofBlock(int x, int y, int z, int d) {
        int rel = y - base[storeys];
        int e = d - inset[storeys - 1];
        if (e <= 0) {
            return rel == 0 && storeys > 1 && d - inset[Math.max(0, storeys - 2)] == 1 ? decay.wear(trim, x, y, z) : null;
        }
        if (roof != Roof.FLAT) {
            return pitchedRoof(x, y, z, d, rel);
        }
        if (courtyard && d > COURTYARD) {
            return null;
        }
        if (e == 1 || courtyard && d == COURTYARD) {
            return rel == 0 || rel == 1 && front == Front.GRAND && Math.floorMod(along(x, z), 2) == 0 ? decay.wear(trim, x, y, z) : null;
        }
        return e >= 3 && !inCore(x, z, 1) ? roofClutter(x, z, rel) : null;
    }

    /** Tanks, vents and masts, each inside its own 5-block square so that they never overlap. */
    private String roofClutter(int x, int z, int rel) {
        int cellX = Math.floorDiv(x, 5);
        int cellZ = Math.floorDiv(z, 5);
        int px = Math.floorMod(x, 5);
        int pz = Math.floorMod(z, 5);
        double roll = Rand.roll(phase, cellX, 7, cellZ);
        for (int[] corner : new int[][]{{0, 0}, {2, 0}, {0, 2}, {2, 2}}) {
            int cx = cellX * 5 + corner[0];
            int cz = cellZ * 5 + corner[1];
            if (depthAt(cx, cz) - inset[storeys - 1] < 3 || courtyard && depthAt(cx, cz) >= COURTYARD - 1 || inCore(cx, cz, 1)) {
                return null;
            }
        }
        if (px > 2 || pz > 2) {
            return null;
        }
        if (roll < 0.10) {
            boolean leg = px != 1 && pz != 1;
            return rel < 2 ? leg ? palette.wood() + "_fence" : null : rel < 5 ? palette.wood() + "_planks" : rel == 5 && px == 1 && pz == 1 ? palette.roofSlab() : null;
        }
        if (roll < 0.28) {
            return px < 2 && pz < 2 && rel == 0 ? "light_gray_concrete" : px < 2 && pz < 2 && rel == 1 ? "iron_trapdoor" : null;
        }
        if (roll < 0.33 && storeys > 8) {
            return px == 1 && pz == 1 ? rel < 5 ? "iron_bars" : "lightning_rod" : null;
        }
        return null;
    }

    private String pitchedRoof(int x, int y, int z, int d, int rel) {
        int across = ridgeAlongX ? Math.min(z - box[1], box[3] - z) : Math.min(x - box[0], box[2] - x);
        int span = (ridgeAlongX ? box[3] - box[1] : box[2] - box[0]) + 1;
        int height = Math.min(roofCap, roof == Roof.GABLE ? across : d - 1);
        if (decay.patch(x * 1.3 + 40, z * 1.3) < decay.holes * 0.75 && rel == height) {
            return null;
        }
        if (rel > height) {
            return null;
        }
        if (rel == height) {
            boolean flat = height == roofCap || roof == Roof.GABLE && span % 2 == 1 && across == span / 2;
            int side = roof == Roof.GABLE ? ridgeAlongX ? z - box[1] < box[3] - z ? 2 : 0 : x - box[0] < box[2] - x ? 1 : 3 : uphill(x, z, d);
            if (flat || side < 0) {
                return palette.roofSlab();
            }
            return palette.roofStairs() + "[facing=" + NAMES[side] + "]";
        }
        boolean end = roof == Roof.GABLE && (ridgeAlongX ? x == box[0] || x == box[2] : z == box[1] || z == box[3]);
        return end ? decay.wear(main, x, y, z) : null;
    }

    private int uphill(int x, int z, int d) {
        for (int side = 0; side < 4; side++) {
            if (depthAt(x + SIDES[side][0], z + SIDES[side][1]) > d) {
                return side;
            }
        }
        return -1;
    }

    // ---- Walls

    /** Works out which way a wall through this column runs, and how far along it we are. */
    private void face(int i) {
        int x = minX + i % width;
        int z = minZ + i / width;
        int d = depth[i];
        boolean north = depthAt(x, z - 1) < d;
        boolean south = depthAt(x, z + 1) < d;
        boolean west = depthAt(x - 1, z) < d;
        boolean east = depthAt(x + 1, z) < d;
        if ((north || south) && (east || west)) {
            int sideX = west ? -1 : 1;
            int sideZ = north ? -1 : 1;
            // Real corners stand alone; the little steps of a slanted wall carry on diagonally
            if (depthAt(x + sideX, z - sideZ) < d && depthAt(x - sideX, z + sideZ) < d) {
                facing[i] = (byte) Facing.CORNER.ordinal();
                along[i] = x;
                return;
            }
        } else if (north && straight(x, z, 1, 0, -1, d) || south && straight(x, z, 1, 0, 1, d)) {
            facing[i] = (byte) Facing.ALONG_X.ordinal();
            along[i] = x;
            return;
        } else if (west && straight(x, z, 0, -1, 0, d) || east && straight(x, z, 0, 1, 0, d)) {
            facing[i] = (byte) Facing.ALONG_Z.ordinal();
            along[i] = z;
            return;
        }
        int slopeX = 0;
        int slopeZ = 0;
        for (int dz = -3; dz <= 3; dz++) {
            for (int dx = -3; dx <= 3; dx++) {
                if (depthAt(x + dx, z + dz) >= d) {
                    slopeX += Integer.signum(dx);
                    slopeZ += Integer.signum(dz);
                }
            }
        }
        facing[i] = (byte) Facing.SLANTED.ordinal();
        along[i] = Math.abs(slopeX) > Math.abs(slopeZ) * 1.5 ? z : Math.abs(slopeZ) > Math.abs(slopeX) * 1.5 ? x
                : Math.floorDiv(slopeX * slopeZ > 0 ? x - z : x + z, 2);
    }

    /** True if both neighbours along the wall face the same way. */
    private boolean straight(int x, int z, int alongX, int outX, int outZ, int d) {
        int alongZ = 1 - alongX;
        return depthAt(x + alongX, z + alongZ) >= d && depthAt(x - alongX, z - alongZ) >= d
                && depthAt(x + alongX + outX, z + alongZ + outZ) < d && depthAt(x - alongX + outX, z - alongZ + outZ) < d;
    }

    private Facing facing(int x, int z) {
        return Facing.values()[facing[x - minX + (z - minZ) * width]];
    }

    private boolean corner(int x, int z) {
        return facing(x, z) == Facing.CORNER;
    }

    private int along(int x, int z) {
        return along[x - minX + (z - minZ) * width];
    }

    private static String pick(Rand rand, String... options) {
        return options[rand.nextInt(options.length)];
    }
}
