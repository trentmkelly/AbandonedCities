package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Outpost;
import io.github.trentmkelly.abandonedcities.planner.Outpost.Holder;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Road;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

import static io.github.trentmkelly.abandonedcities.builder.Decay.AIR;

/**
 * People who live on a bridge. Boardwalks run along both edges of the road, huts hang on their outer sides, and a wall
 * of scrap with two ways through closes off each end.
 *
 * <p>Roads run at any angle, but huts are square to the world. A deck fills the wedge between each hut and the boardwalk.
 */
final class BridgeVillage implements Camp {

    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    /** The road's own half width, and where the boardwalk ends. */
    private static final double INNER = RoadBuilder.HIGHWAY;
    private static final double OUTER = INNER + 3;
    /** Wide enough that no gap opens up in a railing that runs diagonally. */
    private static final double RAIL = 1.42;
    /** Huts reach this far from the middle of the road. */
    private static final int REACH = 34;
    /** The widest wedge between a hut and the boardwalk, in blocks. */
    private static final int LONGEST_DECK = 13;
    private static final int MOST_HUTS = 7;
    private static final int HEADROOM = 5;
    private static final String[] SCRAP = {"white_concrete", "red_concrete", "light_blue_concrete", "gray_concrete", "yellow_concrete", "weathered_copper",
            "oxidized_copper", "spruce_planks", "stripped_spruce_log", "light_gray_concrete", "orange_concrete", "cobblestone"};
    private static final String[] AWNINGS = {"red", "yellow", "light_blue", "orange", "lime", "white"};
    private static final String[] CLOTH = {"gray", "black", "gray", "light_gray"};

    /** Where the ground ends and the hut begins, seen from the road. */
    private record Hut(Designed design, int minX, int minZ, int size, int frontX, int frontZ, double side) {

        /** Position along the front, from 0, or outside of it. */
        int aside(int x, int z) {
            return frontX != 0 ? z - minZ : x - minX;
        }

        /** Steps from the front wall towards the road; 1 is right in front of it. */
        int ahead(int x, int z) {
            return switch (frontX) {
                case 1 -> x - (minX + size - 1);
                case -1 -> minX - x;
                default -> frontZ > 0 ? z - (minZ + size - 1) : minZ - z;
            };
        }

        boolean covers(int x, int z) {
            return x >= minX && z >= minZ && x < minX + size && z < minZ + size;
        }

        boolean faces(int x, int z) {
            int aside = aside(x, z);
            int ahead = ahead(x, z);
            return aside >= 0 && aside < size && ahead >= 1 && ahead <= LONGEST_DECK;
        }

        boolean overlaps(Hut other) {
            return minX <= other.minX + other.size && other.minX <= minX + size && minZ <= other.minZ + other.size && other.minZ <= minZ + size;
        }
    }

    private enum Piece { FIRE, STALL, GARDEN, RAIN, HEAP, TARGET, LAMP }

    /** Something that stands on the road itself. */
    private record Furniture(Piece piece, int x, int z, int floor, boolean turned, int variant) {
    }

    private final Outpost outpost;
    private final RoadBuilder road;
    private final Planner planner;
    private final boolean hostile;
    private final Rand rand;
    private final Lines<Road> lines = new Lines<>(REACH + 12);
    private final List<Hut> huts = new ArrayList<>();
    private final List<Furniture> furniture = new ArrayList<>();
    private final int golemX;
    private final int golemZ;

    BridgeVillage(Outpost outpost, RoadBuilder road, Planner planner, List<Design> designs, Skin skin, Decay decay) {
        this.outpost = outpost;
        this.road = road;
        this.planner = planner;
        this.hostile = outpost.holder() == Holder.PILLAGERS;
        this.rand = Rand.at(outpost.luck(), "bridge", 0, 0);
        List<Road.Point> points = outpost.highway().road().points();
        double along = 0;
        for (int i = 1; i < points.size(); i++) {
            Lines.Segment<Road> segment = new Lines.Segment<>(outpost.highway().road(), i, points.get(i - 1).x(), points.get(i - 1).z(),
                    points.get(i).x(), points.get(i).z(), along);
            if (along < outpost.to() + REACH && along + segment.length() > outpost.from() - REACH) {
                lines.add(segment);
            }
            along += segment.length();
        }
        placeHuts(designs, skin, decay);
        furnish();
        double[] spot = at((outpost.from() + outpost.to()) / 2 + 3, 4.6);
        this.golemX = (int) Math.floor(spot[0]);
        this.golemZ = (int) Math.floor(spot[1]);
    }

    @Override
    public boolean covers(double along) {
        return along > outpost.from() && along < outpost.to();
    }

    List<Designed> huts() {
        return huts.stream().map(Hut::design).toList();
    }

    /** x, z and the direction of the road at this distance along it, moved sideways to its right. */
    private double[] at(double along, double across) {
        List<Road.Point> points = outpost.highway().road().points();
        double passed = 0;
        for (int i = 1; ; i++) {
            Road.Point a = points.get(i - 1);
            Road.Point b = points.get(i);
            double length = Math.hypot(b.x() - a.x(), b.z() - a.z());
            if (passed + length >= along || i == points.size() - 1) {
                double t = (along - passed) / Math.max(1e-6, length);
                double dx = (b.x() - a.x()) / Math.max(1e-6, length);
                double dz = (b.z() - a.z()) / Math.max(1e-6, length);
                return new double[]{a.x() + (b.x() - a.x()) * t - dz * across, a.z() + (b.z() - a.z()) * t + dx * across, dx, dz};
            }
            passed += length;
        }
    }

    // ---- Where everything goes

    private void placeHuts(List<Design> designs, Skin skin, Decay decay) {
        List<Design> left = new ArrayList<>();
        double[] next = {outpost.from() + 4 + rand.between(0, 5), outpost.from() + 4 + rand.between(4, 12)};
        while (huts.size() < MOST_HUTS && !designs.isEmpty()) {
            // Whichever side is further behind
            int hand = next[0] <= next[1] ? 0 : 1;
            if (next[hand] > outpost.to() - 8) {
                return;
            }
            if (left.isEmpty()) {
                left.addAll(designs);
                for (int i = left.size(); i > 1; i--) {
                    Collections.swap(left, i - 1, rand.nextInt(i));
                }
            }
            Design design = left.getLast();
            Hut hut = hut(design, next[hand] + design.size / 2.0, hand == 0 ? 1 : -1, skin, decay);
            if (hut == null) {
                next[hand] += 5;
                continue;
            }
            left.removeLast();
            huts.add(hut);
            // Spread out over long bridges, close together on short ones
            double spare = Math.max(0, (outpost.to() - outpost.from()) * 2 / MOST_HUTS - design.size * 1.25 - 4);
            next[hand] += design.size * 1.25 + 3 + spare * rand.between(0.3, 1.4) + rand.between(0, 3);
        }
    }

    /** Null if there is no room for it, or no drop to hang it over. */
    private Hut hut(Design design, double along, int side, Skin skin, Decay decay) {
        double[] spot = at(along, 0);
        double outX = -spot[3] * side;
        double outZ = spot[2] * side;
        int facing = 0;
        for (int i = 1; i < 4; i++) {
            if (SIDES[i][0] * outX + SIDES[i][1] * outZ < SIDES[facing][0] * outX + SIDES[facing][1] * outZ) {
                facing = i;
            }
        }
        int size = design.size;
        double away = OUTER + size / 2.0 * (Math.abs(outX) + Math.abs(outZ));
        for (int push = 0; push < 4; push++) {
            int minX = (int) Math.round(spot[0] + outX * (away + push) - size / 2.0);
            int minZ = (int) Math.round(spot[1] + outZ * (away + push) - size / 2.0);
            if (!isClear(minX, minZ, size, side)) {
                continue;
            }
            int turns = (facing + 2) % 4;
            // Only the way in has to meet the boardwalk without a step
            Designed trial = new Designed(outpost.luck(), design, skin, decay, minX, minZ, 0, turns, 0);
            int[] door = trial.door();
            int steps = 0;
            int x = door[0];
            int z = door[1];
            while (steps <= LONGEST_DECK && Math.abs(lines.nearest(x + 0.5, z + 0.5).across()) >= OUTER) {
                x += SIDES[facing][0];
                z += SIDES[facing][1];
                steps++;
            }
            if (steps > LONGEST_DECK) {
                return null;
            }
            double foot = lines.nearest(x + 0.5, z + 0.5).along();
            if (foot < outpost.from() + 3 || foot > outpost.to() - 3) {
                return null;
            }
            int floor = Math.ceilDiv(halves(foot), 2);
            Hut hut = new Hut(new Designed(outpost.luck(), design, skin, decay, minX, minZ, floor, turns, 0),
                    minX, minZ, size, SIDES[facing][0], SIDES[facing][1], side);
            return huts.stream().anyMatch(hut::overlaps) || !hangs(hut, floor) ? null : hut;
        }
        return null;
    }

    /** True if no part of the plot reaches onto the boardwalk or past the ends of the village. */
    private boolean isClear(int minX, int minZ, int size, int side) {
        for (int i = 0; i < size; i++) {
            for (int[] at : new int[][]{{minX + i, minZ}, {minX + i, minZ + size - 1}, {minX, minZ + i}, {minX + size - 1, minZ + i}}) {
                Lines.Hit<Road> hit = lines.nearest(at[0] + 0.5, at[1] + 0.5);
                if (hit == null || hit.across() * side < OUTER) {
                    return false;
                }
            }
        }
        return true;
    }

    private boolean hangs(Hut hut, int floor) {
        for (int dx = 0; dx <= 2; dx++) {
            for (int dz = 0; dz <= 2; dz++) {
                if (planner.heightAt(hut.minX + dx * hut.size / 2, hut.minZ + dz * hut.size / 2) > floor - 3) {
                    return false;
                }
            }
        }
        return true;
    }

    private void furnish() {
        Piece[] friendly = {Piece.STALL, Piece.FIRE, Piece.GARDEN, Piece.LAMP, Piece.RAIN, Piece.STALL, Piece.LAMP, Piece.GARDEN};
        Piece[] held = {Piece.HEAP, Piece.FIRE, Piece.LAMP, Piece.TARGET, Piece.HEAP};
        Piece[] pieces = hostile ? held : friendly;
        int n = rand.nextInt(pieces.length);
        for (double along = outpost.from() + 9; along < outpost.to() - 8; along += rand.between(10, 14)) {
            Piece piece = pieces[n++ % pieces.length];
            double[] spot = at(along, 0);
            furniture.add(new Furniture(piece, (int) Math.floor(spot[0]), (int) Math.floor(spot[1]), Math.ceilDiv(halves(along), 2),
                    Math.abs(spot[2]) > Math.abs(spot[3]), rand.nextInt(1000)));
        }
        // Lamps along the edge of the road, so that nothing comes out of the dark
        for (double along = outpost.from() + 5; along < outpost.to() - 3; along += 11) {
            for (int side = -1; side <= 1; side += 2) {
                double[] spot = at(along + (side + 1) * 2.7, side * (INNER - 0.4));
                furniture.add(new Furniture(Piece.LAMP, (int) Math.floor(spot[0]), (int) Math.floor(spot[1]),
                        Math.ceilDiv(halves(along + (side + 1) * 2.7), 2), false, rand.nextInt(1000)));
            }
        }
    }

    /** Height of the road's surface in half blocks. */
    private int halves(double along) {
        return (int) Math.round(road.heightAt(along) * 2);
    }

    // ---- Building it

    @Override
    public void build(Canvas canvas) {
        int reach = (int) (outpost.to() - outpost.from()) / 2 + REACH;
        if (Math.max(Math.abs(canvas.minX() + 8 - outpost.x()), Math.abs(canvas.minZ() + 8 - outpost.z())) > reach + 8) {
            return;
        }
        List<Hut> near = huts.stream().filter(hut -> hut.minX < canvas.minX() + 16 + LONGEST_DECK && hut.minX + hut.size > canvas.minX() - LONGEST_DECK
                && hut.minZ < canvas.minZ() + 16 + LONGEST_DECK && hut.minZ + hut.size > canvas.minZ() - LONGEST_DECK).toList();
        for (int x = canvas.minX(); x < canvas.minX() + 16; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                Lines.Hit<Road> hit = lines.nearest(x + 0.5, z + 0.5);
                if (hit != null) {
                    column(canvas, x, z, hit, near);
                }
            }
        }
        furniture.forEach(piece -> build(canvas, piece));
        if (!hostile && golemX >> 4 == canvas.minX() >> 4 && golemZ >> 4 == canvas.minZ() >> 4) {
            canvas.life(golemX, Math.ceilDiv(halves(lines.nearest(golemX + 0.5, golemZ + 0.5).along()), 2), golemZ, "iron_golem", "none");
        }
    }

    private void column(Canvas canvas, int x, int z, Lines.Hit<Road> hit, List<Hut> near) {
        for (Hut hut : near) {
            if (hut.covers(x, z)) {
                String foot = hut.design.blockAt(x, hut.design.bottom(), z);
                for (int y = hut.design.bottom() - 1; foot != null && foot.contains("_log") && y > hut.design.bottom() - 24 && !canvas.isSolid(x, y, z); y--) {
                    canvas.set(x, y, z, foot);
                }
                for (int y = hut.design.bottom(); y < hut.design.top(); y++) {
                    String block = hut.design.blockAt(x, y, z);
                    if (block != null) {
                        Designed.put(canvas, x, y, z, block);
                    }
                }
                return;
            }
        }
        double along = hit.along();
        double across = Math.abs(hit.across());
        if (along <= outpost.from() - 1 || along >= outpost.to() + 1) {
            return;
        }
        int level = halves(along);
        if (across < OUTER) {
            if (across >= INNER) {
                boolean rail = across > OUTER - RAIL && near.stream().noneMatch(hut -> hut.side == Math.signum(hit.across()) && hut.faces(x, z));
                deck(canvas, x, z, level, along, rail);
                // Beams that carry it
                if (Math.floorMod((int) Math.floor(along), 7) < 2) {
                    canvas.set(x, Math.floorDiv(level, 2) - 2, z, "stripped_spruce_log");
                }
            }
            if (Math.min(along - outpost.from(), outpost.to() - along) < 1) {
                gate(canvas, x, z, Math.ceilDiv(level, 2), hit.across());
            }
            return;
        }
        for (Hut hut : near) {
            if (hut.side == Math.signum(hit.across()) && hut.faces(x, z)) {
                int ahead = hut.ahead(x, z);
                int aside = hut.aside(x, z);
                // Slopes from the height of the hut to that of the boardwalk
                double front = Math.abs(lines.nearest(x - hut.frontX * (ahead - 1) + 0.5, z - hut.frontZ * (ahead - 1) + 0.5).across()) - OUTER;
                double weight = Math.min(1, (across - OUTER) / Math.max(1, front));
                int own = (int) Math.round(hut.design.floor() * 2 * weight + level * (1 - weight));
                deck(canvas, x, z, own, along, aside == 0 || aside == hut.size - 1);
                if (Math.floorMod(ahead, 4) == 0) {
                    canvas.set(x, Math.floorDiv(own, 2) - 2, z, "stripped_spruce_log");
                }
                return;
            }
        }
    }

    /** One column of planks, with an even or a half height. */
    private void deck(Canvas canvas, int x, int z, int halves, double along, boolean rail) {
        boolean slab = Math.floorMod(halves, 2) == 1;
        int top = Math.floorDiv(halves, 2) - (slab ? 0 : 1);
        String wood = roll((int) Math.floor(along / 2), 1, 0) < 0.3 ? "oak" : roll((int) Math.floor(along / 2), 2, 0) < 0.12 ? "birch" : "spruce";
        for (int y = top + 1; y <= top + HEADROOM; y++) {
            canvas.set(x, y, z, AIR);
        }
        if (slab) {
            canvas.set(x, top - 1, z, wood + "_planks");
        }
        // A railing needs something whole to stand on
        canvas.set(x, top, z, slab && !rail ? wood + "_slab" : wood + "_planks");
        if (rail) {
            canvas.set(x, top + 1, z, roll((int) Math.floor(along / 6), 3, 0) < 0.22 ? "iron_bars" : "spruce_fence");
        }
    }

    /** A wall of car bodies and doors across the road, with a way through on either side of the middle. */
    private void gate(Canvas canvas, int x, int z, int floor, double across) {
        double aside = Math.abs(across);
        boolean way = aside > 1.8 && aside < 4.8;
        boolean post = !way && aside > 0.9 && aside < 5.8;
        int height = post ? 5 : 3 + (roll(x, 4, z) < 0.25 ? 1 : 0);
        canvas.set(x, floor - 1, z, "gray_concrete");
        for (int y = floor; y < floor + 7; y++) {
            int layer = y - floor;
            String panel = SCRAP[(int) (roll((int) Math.floor(across / 2.5), layer / 2, 7) * SCRAP.length)];
            String block = way ? layer == 4 ? "stripped_spruce_log" : AIR
                    : layer < height ? post ? "stripped_spruce_log" : panel : AIR;
            if (way && layer == 5) {
                String[] colours = hostile ? CLOTH : AWNINGS;
                block = colours[(int) (roll((int) Math.floor(across), 5, 0) * colours.length)] + "_carpet";
            } else if (post && layer == 5) {
                block = "lantern";
            }
            canvas.set(x, y, z, block);
        }
    }

    private void build(Canvas canvas, Furniture piece) {
        if (piece.x < canvas.minX() - 4 || piece.x > canvas.minX() + 19 || piece.z < canvas.minZ() - 4 || piece.z > canvas.minZ() + 19) {
            return;
        }
        String[] colours = hostile ? CLOTH : AWNINGS;
        String colour = colours[piece.variant % colours.length];
        String axis = piece.turned ? "z" : "x";
        switch (piece.piece) {
            case LAMP -> {
                set(canvas, piece, 0, 0, 0, "spruce_fence");
                set(canvas, piece, 0, 1, 0, "spruce_fence");
                set(canvas, piece, 0, 2, 0, "lantern");
            }
            case FIRE -> {
                set(canvas, piece, 0, 0, 0, "campfire[lit=true]");
                for (int side = -2; side <= 2; side += 4) {
                    for (int i = -1; i <= 1; i++) {
                        set(canvas, piece, i, 0, side, "stripped_spruce_log[axis=" + axis + "]");
                    }
                }
                set(canvas, piece, 2, 0, 1, "barrel[facing=up]");
            }
            case STALL -> {
                for (int i = -2; i <= 2; i++) {
                    for (int j = -1; j <= 1; j++) {
                        set(canvas, piece, i, 3, j, (i % 2 == 0 ? "white" : colour) + "_wool");
                    }
                    if (Math.abs(i) < 2) {
                        String[] goods = {"melon", "pumpkin", "hay_block", "bookshelf", "dried_kelp_block", "decorated_pot"};
                        set(canvas, piece, i, 0, 0, goods[(piece.variant + i + 1) % goods.length]);
                    }
                }
                for (int i = -2; i <= 2; i += 4) {
                    for (int y = 0; y < 3; y++) {
                        set(canvas, piece, i, y, 0, "spruce_fence");
                    }
                }
                set(canvas, piece, 0, 2, 1, "lantern[hanging=true]");
            }
            case GARDEN -> {
                for (int i = -2; i <= 2; i++) {
                    for (int j = -2; j <= 2; j++) {
                        boolean rim = Math.abs(i) == 2 || Math.abs(j) == 2;
                        String[] crops = {"wheat[age=7]", "carrots[age=7]", "potatoes[age=7]", "beetroots[age=3]"};
                        // Water stays where it is as long as something is on every side of it
                        set(canvas, piece, i, 0, j, rim ? "stripped_oak_log[axis=" + (Math.abs(j) == 2 ? axis : axis.equals("x") ? "z" : "x") + "]"
                                : i == 0 && j == 0 ? "water" : "farmland[moisture=7]");
                        set(canvas, piece, i, 1, j, rim || i == 0 && j == 0 ? AIR : crops[(piece.variant + (i + 1)) % crops.length]);
                    }
                }
            }
            case RAIN -> {
                set(canvas, piece, 0, 0, 0, "water_cauldron[level=3]");
                set(canvas, piece, 1, 0, 0, "barrel[facing=up]");
                set(canvas, piece, 1, 1, 0, "potted_fern");
                set(canvas, piece, 0, 0, 1, "decorated_pot");
                set(canvas, piece, -1, 0, 0, "flowering_azalea");
            }
            case HEAP -> {
                set(canvas, piece, 0, 0, 0, "barrel[facing=up]");
                set(canvas, piece, 0, 1, 0, colour + "_wool");
                set(canvas, piece, 1, 0, 0, "bookshelf");
                set(canvas, piece, -1, 0, 0, "hay_block");
                set(canvas, piece, 0, 0, -1, "red_wool");
                set(canvas, piece, 1, 0, -1, "barrel[facing=up]");
                set(canvas, piece, -1, 0, 1, "decorated_pot");
                set(canvas, piece, 0, 0, 1, Building.LOOT + "warehouse[facing=south]");
            }
            case TARGET -> {
                set(canvas, piece, 0, 0, 0, "hay_block");
                set(canvas, piece, 0, 1, 0, "target");
                set(canvas, piece, 1, 0, 0, "hay_block");
                set(canvas, piece, -1, 0, 0, "spruce_fence");
            }
        }
    }

    /** One block, where {@code i} runs across the road if the piece is turned. */
    private static void set(Canvas canvas, Furniture piece, int i, int up, int j, String block) {
        int x = piece.x + (piece.turned ? j : i);
        int z = piece.z + (piece.turned ? i : j);
        if (x >> 4 != canvas.minX() >> 4 || z >> 4 != canvas.minZ() >> 4) {
            return;
        }
        if (up == 0) {
            // The road may be half a block lower here
            canvas.set(x, piece.floor - 1, z, "gray_concrete");
        }
        Designed.put(canvas, x, piece.floor + up, z, block);
    }

    private double roll(int x, int y, int z) {
        return Rand.roll(outpost.luck(), x, y, z);
    }
}
