package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Cavern;
import io.github.trentmkelly.abandonedcities.planner.CityPlan;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.NetherTerrain;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.List;

import static io.github.trentmkelly.abandonedcities.builder.Decay.AIR;

/**
 * What hangs from the roof of a Nether city: towers built upside down, great chains, cages, glowstone and dripping rock.
 * Also the pillars of rock that hold the roof up. Each thing has a square of its own in one of several grids, so any
 * chunk can tell what reaches into it without knowing the rest of the city.
 */
final class Ceiling {

    /** Everything that hangs is rooted this high up, inside the rock. */
    private static final int ROOT = 122;
    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    private static final String[] NAMES = {"north", "east", "south", "west"};

    /** Something in a grid. Squares are {@code size} wide, and nothing is wider than {@code size - 2 * margin}. */
    private enum Grid {
        PILLAR(72, 13), DESIGN(128, 20), TOWER(54, 10), CHAIN(46, 7), CAGE(23, 3), DRIP(13, 5);

        final int size;
        final int margin;

        Grid(int size, int margin) {
            this.size = size;
            this.margin = margin;
        }
    }

    /**
     * @param bottom  lowest layer it may reach
     * @param roof    first layer of rock above its middle
     */
    private record Spot(int x, int z, int bottom, int roof, Rand rand) {
    }

    private final Site site;
    private final Cavern cavern;
    private final LotMap lots;
    private final Decay decay;
    private final Palette palette;
    private final List<Design> designs;
    private final boolean hanging;
    private final boolean chained;
    private final boolean pillared;

    /** @param designs  hand-drawn things to hang from the roof */
    Ceiling(Site site, List<Design> designs) {
        this.site = site;
        this.cavern = site.layout.cavern();
        this.lots = site.layout.lots();
        // What hangs there is either still up or on the ground already
        this.decay = site.decay.withoutHeaps(site.identity.ending());
        this.palette = site.palette;
        this.designs = designs;
        this.hanging = site.identity.has("hanging_city");
        this.chained = site.identity.has("great_chains");
        this.pillared = site.identity.has("pillars");
    }

    void build(Underworld canvas) {
        for (Grid grid : Grid.values()) {
            int reach = grid.size / 2;
            for (int gx = Math.floorDiv(canvas.minX() - reach, grid.size); gx <= Math.floorDiv(canvas.minX() + 15 + reach, grid.size); gx++) {
                for (int gz = Math.floorDiv(canvas.minZ() - reach, grid.size); gz <= Math.floorDiv(canvas.minZ() + 15 + reach, grid.size); gz++) {
                    Rand rand = Rand.at(site.seed, "ceiling/" + grid, gx, gz);
                    int x = gx * grid.size + grid.margin + rand.nextInt(grid.size - grid.margin * 2);
                    int z = gz * grid.size + grid.margin + rand.nextInt(grid.size - grid.margin * 2);
                    if (site.layout.cavern().openness(x, z) > 0.2) {
                        hang(canvas, grid, x, z, rand);
                    }
                }
            }
        }
    }

    private void hang(Underworld canvas, Grid grid, int x, int z, Rand rand) {
        boolean builtByHand = grid != Grid.DRIP && grid != Grid.PILLAR;
        if (builtByHand && site.decay.roll(x, 51, z) < Mood.at(site.decay.damage, 0, 0, 0, 0, 0.15, 0.5, 0.85)) {
            return;
        }
        switch (grid) {
            case PILLAR -> pillar(canvas, x, z, rand);
            case DESIGN -> {
                if (!designs.isEmpty() && rand.chance(hanging ? 0.8 : 0.4) && plan().densityAt(x, z) > 0.2) {
                    design(canvas, x, z, rand);
                }
            }
            case TOWER -> {
                if (rand.chance(hanging ? 0.75 : 0.14) && !isInTheWay(x, z)) {
                    tower(canvas, x, z, rand);
                }
            }
            case CHAIN -> {
                if (rand.chance(chained ? 0.75 : 0.12)) {
                    chain(canvas, x, z, rand);
                }
            }
            case CAGE -> {
                if (rand.chance(chained ? 0.35 : 0.2)) {
                    cage(canvas, x, z, rand);
                }
            }
            case DRIP -> drip(canvas, x, z, rand);
        }
    }

    /** True close to a landmark, which deserves to be seen. */
    private boolean isInTheWay(int x, int z) {
        return plan().landmarks().stream().anyMatch(landmark ->
                Math.max(Math.abs(landmark.x() - x), Math.abs(landmark.z() - z)) < landmark.type().size() / 2 + 20);
    }

    private CityPlan plan() {
        return site.layout.plan();
    }

    /** Room to hang something this wide here, or null if there is too little. */
    private Spot spot(int x, int z, int radius, int least, Rand rand) {
        int highest = 0;
        int roof = Cavern.HIGHEST;
        for (int dx = -radius; dx <= radius; dx += Math.max(1, radius / 2)) {
            for (int dz = -radius; dz <= radius; dz += Math.max(1, radius / 2)) {
                highest = Math.max(highest, topAt(x + dx, z + dz));
                double floor = plan().heightAt(x + dx, z + dz);
                roof = Math.min(roof, cavern.roofAt(x + dx + 0.5, z + dz + 0.5, floor));
            }
        }
        return roof - highest < least ? null : new Spot(x, z, highest, roof, rand);
    }

    /** The lowest layer that is free of buildings and traffic here. */
    private int topAt(int x, int z) {
        int street = (int) Math.max(plan().heightAt(x, z), site.ground.level(x, z)) + 14;
        Lot lot = lots.lotAt(x, z);
        if (lot != null && (lot.use() == Lot.Use.PARK || lot.use() == Lot.Use.PLAZA)) {
            Designed monument = site.monument(lot);
            return monument == null ? street : Math.max(street, monument.top() + 4);
        }
        Structure structure = lots.isBuilt(x, z) ? site.structure(lot) : null;
        return structure == null ? street : Math.max(street, structure.top() + 4);
    }

    // ---- Rock

    /** Holds up the roof where nobody built anything. */
    private void pillar(Underworld canvas, int x, int z, Rand rand) {
        double radius = rand.between(3, 6.5);
        if (!rand.chance(pillared ? 0.95 : 0.35)) {
            return;
        }
        int wide = (int) radius + 4;
        for (int dx = -wide; dx <= wide; dx += 2) {
            for (int dz = -wide; dz <= wide; dz += 2) {
                if (lots.lotAt(x + dx, z + dz) != null || lots.roadAt(x + dx, z + dz) != null || lots.isPavement(x + dx, z + dz)) {
                    return;
                }
            }
        }
        double middle = rand.between(62, 84);
        each(canvas, x, z, wide + 3, (px, pz) -> {
            double away = Math.hypot(px - x, pz - z) + (decay.patch(px * 1.3, pz * 1.3) - 0.5) * 2.4;
            for (int y = (int) plan().heightAt(px, pz) - 3; y < ROOT; y++) {
                double flare = Math.pow(Math.abs(y - middle) / 40, 2.4) * 5;
                if (away < radius + flare && !canvas.isSolid(px, y, pz)) {
                    canvas.place(px, y, pz, stone(px, y, pz));
                }
            }
        });
    }

    private void drip(Underworld canvas, int x, int z, Rand rand) {
        double kind = rand.nextDouble();
        if (kind > 0.62) {
            return;
        }
        boolean glows = kind < 0.13;
        double radius = glows ? rand.between(1.5, 3.4) : rand.between(1.2, 3.8);
        Spot spot = spot(x, z, (int) radius, 8, rand);
        if (spot == null) {
            return;
        }
        double length = Math.min(spot.roof - spot.bottom, glows ? rand.between(2, 6) : radius * rand.between(1.8, 5));
        each(canvas, x, z, (int) radius + 1, (px, pz) -> {
            double away = Math.hypot(px - x, pz - z) / (radius + 0.5);
            int down = (int) ((1 - away) * length + decay.roll(px, 21, pz) * 2);
            for (int y = ROOT; away < 1 && y >= spot.roof - down; y--) {
                if (!canvas.isSolid(px, y, pz)) {
                    canvas.place(px, y, pz, glows && y < spot.roof + 1 ? "glowstone" : stone(px, y, pz));
                }
            }
        });
    }

    private String stone(int x, int y, int z) {
        double vein = decay.patch(x * 0.5 + y * 0.8, z * 0.5 - y * 0.6);
        return vein < 0.36 ? "blackstone" : vein > 0.68 ? "basalt[axis=y]" : decay.roll(x, y, z) < 0.01 ? "magma_block" : "netherrack";
    }

    // ---- Chains and cages

    /** Links as large as a person, with something heavy at the end. */
    private void chain(Underworld canvas, int x, int z, Rand rand) {
        boolean huge = chained && rand.chance(0.6);
        // Half the width of a link, its thickness, and how far the next one hangs below it
        int half = huge ? 3 : 1;
        int thick = huge ? 2 : 1;
        int step = huge ? 9 : 5;
        Spot spot = spot(x, z, half + 1, 26, rand);
        if (spot == null) {
            return;
        }
        String metal = rand.chance(0.5) ? "blackstone" : "polished_basalt[axis=y]";
        int links = Math.min((spot.roof - spot.bottom - 6) / step, 3 + rand.nextInt(8));
        int end = spot.roof - links * step;
        for (int i = -1; i < links; i++) {
            int low = spot.roof - (i + 1) * step - thick;
            int tall = step + thick * 2;
            boolean alongX = Math.floorMod(i, 2) == 0;
            // Every link reaches into the next
            for (int dy = 0; dy < tall; dy++) {
                for (int side = -half; side <= half; side++) {
                    boolean corner = Math.abs(side) == half && (dy == 0 || dy == tall - 1) && huge;
                    if (corner || Math.abs(side) <= half - thick && dy >= thick && dy < tall - thick) {
                        continue;
                    }
                    for (int deep = 0; deep < thick; deep++) {
                        canvas.place(x + (alongX ? side : deep), low + dy, z + (alongX ? deep : side), metal);
                    }
                }
            }
        }
        // A brazier, or a hook with nothing left on it
        if (rand.chance(0.6)) {
            for (int dx = -2; dx <= 2; dx++) {
                for (int dz = -2; dz <= 2; dz++) {
                    int away = Math.abs(dx) + Math.abs(dz);
                    if (away <= 3) {
                        canvas.place(x + dx, end - 3, z + dz, away <= 2 ? "polished_blackstone_bricks" : "polished_blackstone_brick_slab[type=top]");
                        canvas.place(x + dx, end - 2, z + dz, away == 0 ? "polished_blackstone" : away == 3 ? "nether_brick_wall" : "soul_soil");
                        if (away == 1 || away == 2) {
                            canvas.place(x + dx, end - 1, z + dz, decay.intact || decay.roll(x + dx, 31, z + dz) < 0.6 ? "soul_fire" : AIR);
                        }
                    }
                }
            }
        } else {
            for (int[] part : new int[][]{{0, -2}, {0, -3}, {0, -4}, {1, -5}, {2, -4}, {2, -3}}) {
                canvas.place(x + part[0], end + part[1], z, metal);
            }
        }
    }

    /** A cage for one, on a thin chain. */
    private void cage(Underworld canvas, int x, int z, Rand rand) {
        Spot spot = spot(x, z, 1, 14, rand);
        if (spot == null) {
            return;
        }
        int bottom = spot.bottom + rand.nextInt(Math.max(1, Math.min(26, spot.roof - spot.bottom - 9)));
        for (int y = bottom + 5; y < ROOT && (y < spot.roof || !canvas.isSolid(x, y, z)); y++) {
            canvas.place(x, y, z, "iron_chain");
        }
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                boolean middle = dx == 0 && dz == 0;
                boolean corner = dx != 0 && dz != 0;
                canvas.place(x + dx, bottom, z + dz, middle ? "polished_blackstone_slab[type=top]" : "nether_brick_slab[type=top]");
                canvas.place(x + dx, bottom + 4, z + dz, middle ? "polished_blackstone" : "nether_brick_slab");
                for (int y = bottom + 1; y < bottom + 4 && !middle; y++) {
                    String bars = corner ? "iron_bars[" + (dx < 0 ? "east" : "west") + "=true," + (dz < 0 ? "south" : "north") + "=true]"
                            : dx == 0 ? "iron_bars[east=true,west=true]" : "iron_bars[north=true,south=true]";
                    // Some got out, one way or another
                    boolean broken = !decay.intact && decay.roll(x + dx, y, z + dz) < 0.12;
                    canvas.place(x + dx, y, z + dz, broken ? AIR : bars);
                }
            }
        }
        double tenant = rand.nextDouble();
        if (tenant < 0.45) {
            canvas.place(x, bottom + 1, z, tenant < 0.2 ? "bone_block" : "skeleton_skull[rotation=" + rand.nextInt(16) + "]");
            if (tenant < 0.2) {
                canvas.place(x, bottom + 2, z, tenant < 0.06 ? "wither_skeleton_skull[rotation=6]" : "skeleton_skull[rotation=" + rand.nextInt(16) + "]");
            }
        } else if (tenant < 0.6) {
            canvas.place(x, bottom + 3, z, "soul_lantern[hanging=true]");
        }
    }

    // ---- Buildings

    private void design(Underworld canvas, int x, int z, Rand rand) {
        Design design = designs.get(rand.nextInt(designs.size()));
        int height = design.top - design.bottom;
        Spot spot = spot(x, z, design.size / 2, height + 2, rand);
        if (spot == null) {
            return;
        }
        int minX = x - design.size / 2;
        int minZ = z - design.size / 2;
        Skin skin = new Skin(palette, Skin.walls(palette, rand.nextInt(1 << 20)));
        // The first empty layer of a design is 1
        Designed hung = new Designed(site.seed, design, skin, decay, minX, minZ, spot.roof - design.top + 1, rand.nextInt(4), 0);
        each(canvas, x, z, design.size / 2 + 1, (px, pz) -> {
            if (!hung.covers(px, pz)) {
                return;
            }
            boolean drawn = false;
            for (int y = hung.bottom(); y < hung.top(); y++) {
                String block = hung.blockAt(px, y, pz);
                if (block == null) {
                    continue;
                }
                drawn |= !block.equals(AIR);
                if (block.startsWith(Building.LOOT)) {
                    String table = Skin.nameOf(block);
                    canvas.container(px, y, pz, "chest" + block.substring(table.length()), table.substring(Building.LOOT.length()));
                } else {
                    canvas.place(px, y, pz, block);
                }
            }
            for (int y = hung.top(); drawn && y < ROOT; y++) {
                if (!canvas.isSolid(px, y, pz)) {
                    canvas.place(px, y, pz, stone(px, y, pz));
                }
            }
        });
    }

    /**
     * A tower that grows downwards, narrower with every few floors. If there is open ground below, a shaft with a ladder
     * leads up to it.
     */
    private void tower(Underworld canvas, int x, int z, Rand rand) {
        int radius = 4 + rand.nextInt(4);
        Spot spot = spot(x, z, radius, 20, rand);
        if (spot == null) {
            return;
        }
        int floors = Math.min((spot.roof - spot.bottom - 5) / 4, 3 + rand.nextInt(hanging ? 11 : 7));
        int taper = Math.max(2, floors / (radius - 2) + 1);
        List<List<String>> choices = palette.towers();
        List<String> walls = choices.get(rand.nextInt(choices.size()));
        String glass = rand.chance(0.5) ? "red_stained_glass" : rand.chance(0.5) ? "purple_stained_glass" : "gray_stained_glass";
        int lowest = spot.roof - floors * 4;
        boolean reachable = isFree(x, z - 1) && isFree(x, z);
        String[] loot = {"home", "home", "books", "office", "treasure"};
        int ground = canvas.surface(x, z - 1);
        each(canvas, x, z, radius + 1, (px, pz) -> {
            int dx = px - x;
            int dz = pz - z;
            int ring = Math.max(Math.abs(dx), Math.abs(dz));
            for (int y = ROOT; y >= spot.roof; y--) {
                if (ring <= radius && !canvas.isSolid(px, y, pz)) {
                    canvas.place(px, y, pz, stone(px, y, pz));
                }
            }
            for (int floor = 0; floor < floors; floor++) {
                int wide = Math.max(2, radius - floor / taper);
                int base = spot.roof - (floor + 1) * 4;
                boolean last = floor == floors - 1;
                boolean shaft = dx == 0 && dz == -1;
                if (ring == wide + 1 && floor % taper == taper - 1 && floor < floors - 1) {
                    canvas.place(px, base + 3, pz, decay.wear(walls.getLast(), px, base + 3, pz));
                }
                if (ring > wide) {
                    continue;
                }
                for (int rel = 0; rel < 4; rel++) {
                    int y = base + rel;
                    canvas.place(px, y, pz, shaft ? "ladder[facing=north]" : dx == 0 && dz == 0 ? "polished_blackstone"
                            : room(px, y, pz, dx, dz, wide, ring, rel, floor, walls, glass));
                }
                if (!shaft && ring == wide - 1 && dx == 1 - wide && dz == 1 - wide && wide > 2 && decay.roll(px, base, pz) < 0.35) {
                    canvas.container(px, base + 1, pz, "chest[facing=east]", loot[(int) (decay.roll(pz, base, px) * loot.length)]);
                }
                if (last && ring <= 1 && !shaft) {
                    canvas.place(px, base - 1, pz, "polished_blackstone");
                    canvas.place(px, base - 2, pz, ring == 0 ? "polished_blackstone" : reachable ? "polished_blackstone_wall" : AIR);
                    if (ring == 0 && !reachable) {
                        canvas.place(px, base - 3, pz, "iron_chain");
                        canvas.place(px, base - 4, pz, "soul_lantern[hanging=true]");
                    }
                }
            }
            if (reachable && dx == 0 && (dz == 0 || dz == -1)) {
                for (int y = Math.max(ground, (int) Math.round(site.ground.level(px, pz))); y < lowest; y++) {
                    canvas.place(px, y, pz, dz == 0 ? "polished_blackstone" : "ladder[facing=north]");
                }
            }
        });
    }

    private String room(int x, int y, int z, int dx, int dz, int wide, int ring, int rel, int floor, List<String> walls, String glass) {
        if (ring == wide) {
            boolean corner = Math.abs(dx) == wide && Math.abs(dz) == wide;
            int along = Math.abs(dx) == wide ? dz : dx;
            boolean window = !corner && (rel == 1 || rel == 2) && Math.floorMod(along, 3) != 0;
            if (window) {
                return !decay.intact && decay.roll(x, y, z) > decay.glass ? AIR : glass;
            }
            return decay.wear(corner || rel == 3 ? walls.getLast() : walls.getFirst(), x, y, z);
        }
        if (rel == 0) {
            return !decay.intact && ring > 1 && decay.roll(x, y, z) < decay.holes * 0.4 ? AIR : palette.floor();
        }
        if (rel == 3 && dx == 1 && dz == 1) {
            return decay.intact || decay.roll(x, y, z) < 0.3 ? "soul_lantern[hanging=true]" : AIR;
        }
        if (rel == 1 && ring == wide - 1 && dx > 0 && decay.roll(x, y, z) < 0.25) {
            return floor % 2 == 0 ? "bookshelf" : palette.wood() + "_slab";
        }
        return AIR;
    }

    /** True for open ground that a shaft may come down on. */
    private boolean isFree(int x, int z) {
        Lot lot = lots.lotAt(x, z);
        Designed monument = lot != null && (lot.use() == Lot.Use.PARK || lot.use() == Lot.Use.PLAZA) ? site.monument(lot) : null;
        return lots.roadAt(x, z) == null && !lots.isBuilt(x, z) && (monument == null || !monument.covers(x, z))
                && plan().heightAt(x, z) > NetherTerrain.SEA + 2;
    }

    private interface Column {
        void build(int x, int z);
    }

    /** Runs this for every column of the chunk that lies close enough. */
    private static void each(Canvas canvas, int x, int z, int reach, Column column) {
        for (int px = Math.max(canvas.minX(), x - reach); px <= Math.min(canvas.minX() + 15, x + reach); px++) {
            for (int pz = Math.max(canvas.minZ(), z - reach); pz <= Math.min(canvas.minZ() + 15, z + reach); pz++) {
                column.build(px, pz);
            }
        }
    }
}
