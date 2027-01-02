package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.GreatSite;
import io.github.trentmkelly.abandonedcities.planner.Noise;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.IntBinaryOperator;

import static io.github.trentmkelly.abandonedcities.builder.Decay.AIR;

/** One great site, ready to be built: the land graded, then roads, whatever joins the parts, and the parts themselves. */
final class GreatWorks {

    /** What all of them are made of. */
    record Stock(Map<String, Palette> palettes, Map<String, List<String>> worn, Map<String, Design> designs) {

        static Stock of(Map<String, Palette> palettes, Map<String, List<String>> worn) {
            Map<String, Design> designs = new HashMap<>();
            Design.in(List.of("site/")).values().forEach(list -> list.forEach(design -> designs.put(design.id, design)));
            return new Stock(palettes, worn, Map.copyOf(designs));
        }
    }

    /** Level ground, in blocks of the world. {@code low} ground was dug out of the land around it. */
    private record Pad(int minX, int minZ, int maxX, int maxZ, int level, boolean low, boolean wild) {

        double distance(int x, int z) {
            return Math.hypot(Math.max(0, Math.max(minX - x, x - maxX)), Math.max(0, Math.max(minZ - z, z - maxZ)));
        }
    }

    private record Placed(GreatPlan.Plot plot, Designed design, int middleX, int middleZ, int turns, int floor) {
    }

    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    private static final List<String> NAMES = List.of("north", "east", "south", "west");
    /** Distance between the legs of something that crosses open ground. */
    private static final int LEGS = 9;
    private static final int ROCK_FACE = 12;
    /** Nothing is ever dug or filled further than this. */
    private static final double FAR = 1000;

    private final GreatSite site;
    private final GreatPlan plan;
    private final boolean atSea;
    private final int sea;
    private final Palette palette;
    private final Skin skin;
    private final Decay decay;
    private final Noise hills;
    private final List<Placed> placed = new ArrayList<>();
    private final List<Pad> pads = new ArrayList<>();
    private final Map<List<Integer>, String> rails;
    /** For all parts together, or null until somebody asks. */
    private volatile Spawners spawners;

    /** @param land  rough height of the natural land */
    GreatWorks(GreatSite site, Stock stock, IntBinaryOperator land, int sea, int damage) {
        this.site = site;
        this.sea = sea;
        this.plan = new GreatPlan(site, stock.designs, (x, z) -> land.applyAsInt(worldX(x, z), worldZ(x, z)) - site.floor());
        this.atSea = site.kind() == GreatSite.Kind.SEA_PLATFORM;
        Rand rand = Rand.at(site.luck(), "great works", 0, 0);
        this.palette = stock.palettes.get(site.identity().material().id());
        // Nothing of this size ever comes down altogether
        this.decay = new Decay(site.luck(), site.identity().ending(), stock.worn, Math.min(damage, Mood.BATTERED));
        this.hills = new Noise(site.luck());
        this.skin = new Skin(palette, Skin.walls(palette, rand.nextInt(1 << 20)));
        for (GreatPlan.Plot plot : plan.plots) {
            int middleX = worldX(plot.middleX(), plot.middleZ());
            int middleZ = worldZ(plot.middleX(), plot.middleZ());
            int turns = (site.turns() + plot.turns()) % 4;
            int half = plot.design().size / 2;
            int floor = site.floor() + plot.up();
            placed.add(new Placed(plot, Designed.lasting(site.luck(), plot.design(), skin, decay, middleX - half, middleZ - half, floor, turns), middleX, middleZ, turns, floor));
            if (!atSea) {
                addPads(plot);
            }
        }
        for (GreatPlan.Hanging cabin : plan.hanging) {
            int middleX = worldX(cabin.x(), cabin.z());
            int middleZ = worldZ(cabin.x(), cabin.z());
            int half = cabin.design().size / 2;
            int floor = site.floor() + cabin.y();
            placed.add(new Placed(null, Designed.lasting(site.luck(), cabin.design(), skin, decay, middleX - half, middleZ - half, floor, site.turns()), middleX, middleZ, site.turns(), floor));
        }
        this.rails = plan.ring == null ? Map.of() : plan.ring.rails();
        for (GreatPlan.Lane lane : plan.lanes) {
            pads.add(pad(lane.minX(), lane.minZ(), lane.maxX(), lane.maxZ(), site.floor(), false, false));
        }
    }

    /** True on the plot of any design. */
    private boolean isBuilt(int x, int z) {
        return placed.stream().anyMatch(part -> part.design.covers(x, z));
    }

    private void addPads(GreatPlan.Plot plot) {
        Design design = plot.design();
        int level = site.floor() + plot.up();
        int split = Math.max(design.cliff, design.sea);
        for (int part = 0; part < 2; part++) {
            // North of a cliff the land is lower, and north of a shore there is none
            if (part == 0 && (design.cliff == 0 || split == 0) || part == 1 && split >= design.size) {
                continue;
            }
            int from = part == 0 ? 0 : split;
            int to = part == 0 ? split - 1 : design.size - 1;
            int[] a = GreatSite.turn(-design.size / 2, from - design.size / 2, plot.turns());
            int[] b = GreatSite.turn(design.size / 2, to - design.size / 2, plot.turns());
            pads.add(pad(plot.middleX() + Math.min(a[0], b[0]), plot.middleZ() + Math.min(a[1], b[1]), plot.middleX() + Math.max(a[0], b[0]), plot.middleZ() + Math.max(a[1], b[1]),
                    part == 0 ? level - design.drop : level, plan.pit != null && (part == 0 || plot.up() < 0), plot.wild()));
        }
    }

    private Pad pad(int minX, int minZ, int maxX, int maxZ, int level, boolean low, boolean wild) {
        int ax = worldX(minX, minZ);
        int az = worldZ(minX, minZ);
        int bx = worldX(maxX, maxZ);
        int bz = worldZ(maxX, maxZ);
        return new Pad(Math.min(ax, bx), Math.min(az, bz), Math.max(ax, bx), Math.max(az, bz), level, low, wild);
    }

    // ---- Turning

    private int worldX(int x, int z) {
        return site.world(x, z)[0];
    }

    private int worldZ(int x, int z) {
        return site.world(x, z)[1];
    }

    private static int[] at(Placed part, double x, double z) {
        int half = part.plot.design().size / 2;
        int[] away = GreatSite.turn((int) Math.round(x) - half, (int) Math.round(z) - half, part.turns);
        return new int[]{part.middleX + away[0], part.middleZ + away[1]};
    }

    private Placed placed(GreatPlan.Plot plot) {
        return placed.get(plan.plots.indexOf(plot));
    }

    // ---- Building

    void build(Canvas canvas) {
        int minX = canvas.minX();
        int minZ = canvas.minZ();
        if (!atSea) {
            List<Pad> near = pads.stream().filter(pad -> pad.distance(minX + 8, minZ + 8) < GreatSite.SLOPE + 12).toList();
            for (int x = minX; x < minX + 16; x++) {
                for (int z = minZ; z < minZ + 16; z++) {
                    shape(canvas, near, x, z);
                    if (plan.ring != null) {
                        bore(canvas, x, z);
                    }
                }
            }
            plan.lanes.forEach(lane -> pave(canvas, lane));
        }
        plan.stretches.forEach(stretch -> extend(canvas, stretch));
        plan.wires.forEach(wire -> hang(canvas, wire));
        for (Placed part : placed) {
            raise(canvas, part);
        }
    }

    /** Once everything is built: puts mob spawners into every part that has rooms, this many into one of ordinary size. */
    void addSpawners(Canvas canvas, int count) {
        spawners(count).build(canvas);
    }

    Spawners spawners(int count) {
        Spawners known = spawners;
        if (known == null || known.count() != count) {
            List<Spawners.Spot> all = new ArrayList<>();
            for (Placed part : placed) {
                // Cabins that hang on a wire are too small to share with anybody
                if (part.plot != null) {
                    all.addAll(Spawners.in(part.design, site.luck(), count).spots());
                }
            }
            known = new Spawners(count, List.copyOf(all));
            spawners = known;
        }
        return known;
    }

    private void raise(Canvas canvas, Placed part) {
        Design design = part.design.design;
        int half = design.size / 2;
        boolean piles = atSea && !design.id.contains("ship");
        for (int x = Math.max(canvas.minX(), part.middleX - half); x <= Math.min(canvas.minX() + 15, part.middleX + half); x++) {
            for (int z = Math.max(canvas.minZ(), part.middleZ - half); z <= Math.min(canvas.minZ() + 15, part.middleZ + half); z++) {
                int bottom = part.design.bottom();
                int bed = piles ? canvas.surface(x, z) : bottom;
                for (int y = bottom; y < part.design.top(); y++) {
                    String block = part.design.blockAt(x, y, z);
                    if (block != null) {
                        Designed.put(canvas, x, y, z, block);
                        if (y == bottom && bed < bottom && !block.equals(AIR) && !block.equals("water")) {
                            for (int down = bed - 2; down < bottom; down++) {
                                canvas.set(x, down, z, block);
                            }
                        }
                    }
                }
            }
        }
    }

    // ---- Land

    /** How far the land may rise or fall on the way from level ground to the wild. */
    private double slope(double distance, double hill) {
        double away = Math.max(0, distance - 2);
        return away * (0.16 + 0.16 * hill) + away * away * 0.011;
    }

    /** The same on a mountain, where nobody moves more rock than necessary. */
    private static double steep(double distance, double hill) {
        return Math.max(0, distance - 1) * (0.55 + 0.5 * hill) + distance * distance * 0.01;
    }

    /** The same for a bank of sand that runs out into the sea. */
    private static double shoal(double distance, double hill) {
        double deep = Math.max(0, distance - 26 - hill * 14);
        return distance * (0.02 + 0.09 * hill) + distance * distance * 0.0012 + deep * deep * 0.03;
    }

    /** The same for a hill that was piled up for whatever stands on it. */
    private static double knoll(int height, double distance, double hill) {
        double t = Math.min(1, distance / (GreatSite.SLOPE * (0.72 + 0.4 * hill)));
        return (height + 6) * t * t * (3 - 2 * t) * (1.1 - 0.2 * hill) + distance * 0.12;
    }

    private void shape(Canvas canvas, List<Pad> near, int x, int z) {
        int natural = canvas.surface(x, z);
        int[] at = site.planned(x, z);
        Pit pit = plan.pit;
        boolean dug = pit != null && pit.distance(at[0], at[1]) <= 0;
        double hill = Math.max(0, Math.min(1, hills.fractal(x / 37.0, z / 37.0, 2) + 0.5));
        double least = -FAR;
        double most = FAR;
        Pad here = null;
        for (Pad pad : near) {
            double distance = pad.distance(x, z);
            if (distance <= 0) {
                here = here == null || pad.level != site.floor() ? pad : here;
            } else if (distance < GreatSite.SLOPE && !dug && !pad.low) {
                double slope = pad.wild ? steep(distance, hill) : pad.level > site.floor() ? knoll(pad.level - site.floor(), distance, hill) : slope(distance, hill);
                least = Math.max(least, pad.level - (plan.beach ? shoal(distance, hill) : slope));
                most = Math.min(most, pad.level + slope);
            } else if (distance < 16 && dug && pad.low) {
                least = Math.max(least, pad.level - distance * 0.5);
                most = Math.min(most, pad.level + distance * 0.5);
            }
        }
        if (plan.pond != null && here == null && pool(canvas, at, natural, x, z)) {
            return;
        }
        double level;
        if (here != null) {
            level = here.level;
        } else if (dug) {
            level = Math.max(least, Math.min(most, site.floor() + pit.level(at[0], at[1])));
        } else {
            double from = pit != null ? pit.distance(at[0], at[1]) : shore(at);
            if (from < GreatSite.SLOPE) {
                least = Math.max(least, site.floor() - slope(from, hill));
                most = Math.min(most, site.floor() + slope(from, hill));
            }
            level = least > most ? (least + most) / 2 : Math.max(least, Math.min(most, natural));
        }
        int ground = (int) Math.round(level);
        grade(canvas, x, z, natural, ground, dug || here != null && here.low);
        if (here == null && isTrail(at[0], at[1])) {
            canvas.set(x, ground - 1, z, decay.roll(x, ground, z) < 0.5 ? "gravel" : decay.roll(z, ground, x) < 0.6 ? "coarse_dirt" : "packed_mud");
        }
        if (pit != null && !dug && pit.distance(at[0], at[1]) < 2.5) {
            face(canvas, x, z, (int) Math.round(level) - 2);
        }
    }

    private boolean isTrail(int x, int z) {
        for (GreatPlan.Trail trail : plan.trails) {
            for (int i = 1; i < trail.points().length; i++) {
                int[] a = trail.points()[i - 1];
                int[] b = trail.points()[i];
                double dx = b[0] - a[0];
                double dz = b[1] - a[1];
                double t = Math.clamp(((x - a[0]) * dx + (z - a[1]) * dz) / Math.max(1, dx * dx + dz * dz), 0.0, 1.0);
                if (Math.hypot(a[0] + dx * t - x, a[1] + dz * t - z) < 1.6) {
                    return true;
                }
            }
        }
        return false;
    }

    private void grade(Canvas canvas, int x, int z, int natural, int level, boolean dug) {
        String top = plan.beach && level <= sea + 3 ? "sand" : canvas.topBlock(x, z);
        // A river that used to be here would otherwise stand in the air
        for (int y = level; y < (dug ? Math.max(natural, sea) : natural); y++) {
            canvas.set(x, y, z, AIR);
        }
        for (int y = natural - 1; y < level && level > natural; y++) {
            canvas.set(x, y, z, plan.beach ? y > level - 5 ? "sandstone" : "stone" : "dirt");
        }
        if (dug) {
            canvas.set(x, level - 1, z, plan.pit == null ? "coarse_dirt" : plan.pit.floor(x, level - 1, z));
            if (plan.pit != null) {
                face(canvas, x, z, level - 1);
            }
        } else if (level != natural) {
            canvas.set(x, level - 1, z, level - 1 < sea - 1 && top.equals("grass_block") ? "dirt" : top);
        }
    }

    private void face(Canvas canvas, int x, int z, int top) {
        for (int y = top - ROCK_FACE; y < top; y++) {
            canvas.set(x, y, z, plan.pit.rock(x, y, z));
        }
    }

    /** Everything of the ring that is in this column. */
    private void bore(Canvas canvas, int x, int z) {
        int[] at = site.planned(x, z);
        for (int layer = Ring.FLOOR; ; layer++) {
            String block = plan.ring.block(at[0], layer, at[1]);
            if (block == null) {
                break;
            }
            canvas.set(x, site.floor() - 1 + layer, z, decay.intact && block.equals("redstone_lamp") ? "redstone_lamp[lit=true]" : Skin.wears(block) ? decay.wear(block, x, layer, z) : block);
        }
        String shape = rails.get(List.of(at[0], at[1]));
        if (shape != null && !isBuilt(x, z)) {
            int y = site.floor() + Ring.FLOOR;
            boolean straight = shape.equals("north_south") || shape.equals("east_west");
            boolean push = straight && Math.floorMod(at[0] + at[1], 12) == 0;
            canvas.set(x, y, z, Design.turned((push ? "powered_rail[powered=true,shape=" : "rail[shape=") + shape + "]", site.turns()));
            canvas.set(x, y - 1, z, push ? "redstone_block" : "polished_andesite");
        }
    }

    // ---- Water

    private double shore(int[] at) {
        GreatPlan.Pond pond = plan.pond;
        if (pond == null) {
            return GreatSite.SLOPE;
        }
        double away = Math.hypot((at[0] - pond.x()) / (double) pond.radiusX(), (at[1] - pond.z()) / (double) pond.radiusZ());
        return (away - 1) * Math.min(pond.radiusX(), pond.radiusZ());
    }

    private boolean pool(Canvas canvas, int[] at, int natural, int x, int z) {
        double inside = -shore(at);
        if (inside <= 0) {
            return false;
        }
        int surface = site.floor() - 1;
        int bed = surface - (int) Math.min(plan.pond.depth(), 1 + inside * 1.1);
        for (int y = Math.min(natural, bed - 1); y <= Math.max(natural, surface); y++) {
            canvas.set(x, y, z, y < bed ? "dirt" : y == bed ? decay.roll(x, y, z) < 0.3 ? "gravel" : "clay" : y <= surface ? "water" : AIR);
        }
        return true;
    }

    // ---- Roads

    private void pave(Canvas canvas, GreatPlan.Lane lane) {
        Pad ground = pad(lane.minX(), lane.minZ(), lane.maxX(), lane.maxZ(), 0, false, false);
        boolean eastWest = lane.isEastWest() == (site.turns() % 2 == 0);
        int middle = eastWest ? (ground.minZ + ground.maxZ) / 2 : (ground.minX + ground.maxX) / 2;
        for (int x = Math.max(canvas.minX(), ground.minX); x <= Math.min(canvas.minX() + 15, ground.maxX); x++) {
            for (int z = Math.max(canvas.minZ(), ground.minZ); z <= Math.min(canvas.minZ() + 15, ground.maxZ); z++) {
                int y = site.floor() - 1;
                int along = eastWest ? x : z;
                int aside = (eastWest ? z : x) - middle;
                double patch = decay.patch(x, z);
                double roll = decay.roll(x, y, z);
                boolean lost = !decay.intact && patch + roll * 0.3 < 0.12 + decay.holes * 0.9;
                switch (lane.surface()) {
                    case ROAD -> {
                        if (!lost) {
                            String line = aside == 0 && Math.floorMod(along, 8) < 4 ? "white_concrete" : palette.road();
                            canvas.set(x, y, z, decay.wear(line, x, y, z));
                        } else if (roll < 0.6) {
                            canvas.set(x, y, z, roll < 0.3 ? "gravel" : "coarse_dirt");
                        }
                    }
                    case TRACK -> {
                        if (!lost) {
                            canvas.set(x, y, z, Math.abs(Math.abs(aside) - 2) < 1 && roll < 0.8 ? "packed_mud" : roll < 0.45 ? "gravel" : "coarse_dirt");
                        }
                    }
                    case PATH -> {
                        if (!lost) {
                            canvas.set(x, y, z, decay.wear(palette.paving().getFirst(), x, y, z));
                        }
                    }
                    case RAILS -> {
                        canvas.set(x, y, z, roll < 0.7 ? "gravel" : "coarse_dirt");
                        if (aside == 0 && (decay.intact || Rand.roll(site.luck(), along >> 1, 3, middle) > decay.holes * 0.7)) {
                            canvas.set(x, y + 1, z, "rail[shape=" + (eastWest ? "east_west" : "north_south") + "]");
                        }
                    }
                }
            }
        }
    }

    // ---- Whatever joins the parts

    private void extend(Canvas canvas, GreatPlan.Stretch stretch) {
        Placed from = placed(stretch.from());
        Design design = stretch.from().design();
        Design.Mark mark = stretch.mark();
        int side = NAMES.indexOf(mark.facing());
        int[] ahead = SIDES[(side + from.turns) % 4];
        int[] start = at(from, mark.x(), mark.z());
        int length = stretch.length();
        for (int step = 1; step <= length; step++) {
            int x = start[0] + ahead[0] * step;
            int z = start[1] + ahead[1] * step;
            if (Math.abs(x - canvas.minX() - 8) > 16 + stretch.side() || Math.abs(z - canvas.minZ() - 8) > 16 + stretch.side()) {
                continue;
            }
            int up = Math.round((float) stretch.rise() * step / (length + 1));
            int fallen = stretch.ending() == GreatPlan.Ending.CAVE_IN ? length - step : 99;
            for (int aside = -stretch.side(); aside <= stretch.side(); aside++) {
                // To the right of somebody who looks ahead
                int atX = x - ahead[1] * aside;
                int atZ = z + ahead[0] * aside;
                int fromX = mark.x() - SIDES[side][1] * aside;
                int fromZ = mark.z() + SIDES[side][0] * aside;
                for (int above = stretch.below(); above <= stretch.above(); above++) {
                    int y = from.floor - 1 + mark.y() + above + up;
                    String drawn = design.at(fromX, mark.y() + above, fromZ, 0);
                    if (drawn == null || drawn.startsWith(Building.LOOT) || drawn.startsWith(Design.LIFE)) {
                        drawn = above < 0 || mark.y() < 0 && (Math.abs(aside) == stretch.side() || above == stretch.above()) ? null : AIR;
                    }
                    if (fallen < 6 && above >= 0 && Math.abs(aside) < stretch.side() && above < stretch.above() && above <= 5 - fallen + decay.roll(atX, y, atZ) * 2 - 1) {
                        drawn = decay.roll(atZ, y, atX) < 0.5 ? "cobblestone" : "coarse_dirt";
                    }
                    if (drawn != null) {
                        String block = skin.block(Design.turned(drawn, from.turns));
                        canvas.set(atX, y, atZ, Skin.wears(drawn) ? decay.wear(block, atX, y, atZ) : block);
                    }
                }
                int floor = from.floor - 1 + mark.y() + stretch.below() + up;
                if (stretch.ending() == GreatPlan.Ending.LEGS && step % LEGS == LEGS / 2 && Math.abs(aside) == stretch.side() - 1) {
                    for (int y = site.floor() - 2; y < floor; y++) {
                        canvas.set(atX, y, atZ, "light_gray_concrete");
                    }
                }
                if (stretch.ending() == GreatPlan.Ending.ELBOW && step > length - stretch.side() * 2 - 1) {
                    String casing = design.at(mark.x(), mark.y() + stretch.above(), mark.z(), 0);
                    for (int y = site.floor() - 2; casing != null && y <= from.floor - 1 + mark.y() + stretch.above(); y++) {
                        canvas.set(atX, y, atZ, skin.block(Design.turned(casing, from.turns)));
                    }
                }
            }
        }
    }

    private void hang(Canvas canvas, GreatPlan.Wire wire) {
        Placed a = placed(wire.from());
        Placed b = placed(wire.to());
        int[] from = at(a, wire.start().x(), wire.start().z());
        int[] to = at(b, wire.end().x(), wire.end().z());
        cable(canvas, from[0], a.floor - 1 + wire.start().y(), from[1], to[0], b.floor - 1 + wire.end().y(), to[1]);
    }

    /** How far the middle of a cable of this length hangs down. */
    static double sag(int length) {
        return length * length / 1800.0 + length * 0.02;
    }

    /** Hangs between both ends, but leaves the blocks there alone. */
    static void cable(Canvas canvas, int fromX, int fromY, int fromZ, int toX, int toY, int toZ) {
        int dx = toX - fromX;
        int dz = toZ - fromZ;
        if (Math.max(fromX, toX) < canvas.minX() || Math.min(fromX, toX) > canvas.minX() + 15 || Math.max(fromZ, toZ) < canvas.minZ() || Math.min(fromZ, toZ) > canvas.minZ() + 15) {
            return;
        }
        boolean eastWest = Math.abs(dx) >= Math.abs(dz);
        int length = Math.max(Math.abs(dx), Math.abs(dz));
        double sag = sag(length);
        for (int step = 1; step < length; step++) {
            double t = step / (double) length;
            int x = (int) Math.round(fromX + dx * t);
            int z = (int) Math.round(fromZ + dz * t);
            if (x >> 4 == canvas.minX() >> 4 && z >> 4 == canvas.minZ() >> 4) {
                canvas.set(x, (int) Math.round(fromY + (toY - fromY) * t - sag * 4 * t * (1 - t)), z, "iron_chain[axis=" + (eastWest ? "x" : "z") + "]");
            }
        }
    }
}
