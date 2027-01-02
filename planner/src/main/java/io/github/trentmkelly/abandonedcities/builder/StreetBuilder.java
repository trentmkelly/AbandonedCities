package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.CityPlan;
import io.github.trentmkelly.abandonedcities.planner.Lot;
import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Street;
import io.github.trentmkelly.abandonedcities.planner.Street.Kind;

import java.util.List;

import static io.github.trentmkelly.abandonedcities.builder.Decay.AIR;

/** Everything at ground level: graded land, roads, pavements, canals, gardens, parks, and what has settled on them. */
final class StreetBuilder {

    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    private static final String[] NAMES = {"north", "east", "south", "west"};
    private static final int QUAY = 14;
    private static final String[] CROPS = {"wheat", "wheat", "wheat", "carrots", "potatoes", "beetroots", "pumpkin", "melon"};

    private final Site site;
    private final Canvas canvas;
    private final CityPlan plan;
    private final LotMap lots;
    private final Decay decay;
    private final Palette palette;
    private final int sea;

    StreetBuilder(Site site, Canvas canvas) {
        this.site = site;
        this.canvas = canvas;
        this.plan = site.layout.plan();
        this.lots = site.layout.lots();
        this.decay = site.decay;
        this.palette = site.palette;
        this.sea = site.seaLevel();
    }

    void build() {
        for (int x = canvas.minX(); x < canvas.minX() + 16; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                column(x, z);
                if (site.survivors() != null && canvas.isOpen(x, z)) {
                    site.survivors().wall(canvas, x, z);
                }
            }
        }
    }

    private void column(int x, int z) {
        if (!canvas.isOpen(x, z)) {
            return;
        }
        Street.Kind road = lots.roadAt(x, z);
        if (road == Kind.CANAL) {
            canal(x, z);
            return;
        }
        if (road != null || lots.isPavement(x, z)) {
            street(x, z, road);
            return;
        }
        Lot lot = lots.lotAt(x, z);
        switch (lots.isBuilt(x, z) ? site.structure(lot) : null) {
            case Building building -> {
                house(x, z, building);
                return;
            }
            case Designed designed -> {
                designed(x, z, designed);
                return;
            }
            case null, default -> {
            }
        }
        double influence = site.ground.influence(x + 0.5, z + 0.5);
        int surface = canvas.surface(x, z);
        int y = lot != null ? (int) Math.round(site.ground.level(x + 0.5, z + 0.5)) : site.landscaped(x, z, surface);
        if (lot == null && (influence <= 0 || y == surface && y < sea)) {
            return;
        }
        if (y != surface) {
            // Lots that stand far above the land around them need a retaining wall
            fill(x, z, y - 1, lot != null && y - surface > 3 && boundary(x, z, lot) ? palette.foundation() : "dirt");
            // What lay at the bottom of a pond does not belong on a hill
            String top = canvas.topBlock(x, z);
            boolean drained = surface < sea && y >= sea;
            canvas.set(x, y - 1, z, drained || top.equals("air") || top.equals("water") ? "grass_block" : top);
        }
        clear(x, z, y, surface);
        if (lot != null) {
            openLot(x, z, y, lot);
        } else {
            settle(x, z, y, 0, 0.3 * influence);
        }
    }

    // ---- Ground

    /** Solid ground up to and including this height, faced with stone where it drops off steeply. */
    private void fill(int x, int z, int top, String block) {
        int surface = canvas.surface(x, z);
        for (int y = top; y > top - 40 && (y >= surface - 2 || !canvas.isSolid(x, y, z)); y--) {
            canvas.set(x, y, z, block.equals("dirt") && y < top - 4 ? "stone" : block);
        }
    }

    /** Opens the sky above a height, leaving water where the city sank. */
    private void clear(int x, int z, int from, int surface) {
        for (int y = from; y < Math.max(surface, sea); y++) {
            canvas.set(x, y, z, y < sea ? "water" : AIR);
        }
    }

    // ---- Streets

    private void street(int x, int z, Kind kind) {
        int surface = canvas.surface(x, z);
        int crater = kind == null && decay.damage <= Mood.RUINED ? 0 : site.props.craterAt(canvas, x, z);
        int halves = site.ground.halves(x, z) + (kind == null ? 1 : 0) - crater * 2;
        boolean slab = Math.floorMod(halves, 2) == 1;
        int top = Math.floorDiv(halves, 2) - (slab ? 0 : 1);
        boolean bridge = plan.isWater(x, z) && surface < sea - 1;

        Lines.Hit<Street> line = site.streets.nearest(x + 0.5, z + 0.5);
        String full = crater > 0 ? blasted(x, z) : kind == null ? pavement(x, z) : road(x, z, kind, line);
        String half = kind == null && crater == 0 ? palette.pavingSlab() : slabOf(full);
        int under = slab ? top - 1 : top;
        if (bridge) {
            bridge(x, z, under, kind, line);
        } else {
            fill(x, z, under, under - surface > 3 ? palette.foundation() : "stone");
        }
        canvas.set(x, under, z, full);
        if (slab) {
            canvas.set(x, top, z, half + (top < sea ? "[waterlogged=true]" : ""));
        }
        clear(x, z, top + 1, surface);
        if (!bridge) {
            settle(x, z, top + 1, slab ? 1 : 0, kind == null ? 0.7 : 0.5);
        }
    }

    /** Whether it is too early for anything to grow again. */
    private boolean isBare() {
        return decay.damage == Mood.RUBBLE;
    }

    /** Broken ground. The game would plant the trees of the land around the city on anything but mud. */
    private String earth() {
        return isBare() && site.layout.cavern() == null ? "packed_mud" : "coarse_dirt";
    }

    private String blasted(int x, int z) {
        double roll = decay.damage > Mood.RUINED ? decay.roll(x, 31, z) : 0;
        return roll < 0.55 ? earth() : roll < 0.8 || decay.damage < Mood.SHATTERED ? "gravel" : "blackstone";
    }

    private String pavement(int x, int z) {
        List<String> paving = palette.paving();
        double roll = decay.roll(x, 0, z);
        if (decay.patch(x, z) < decay.plants * 0.35) {
            return roll < 0.5 && !isBare() ? "grass_block" : earth();
        }
        return Math.floorMod(x, 4) == 0 || Math.floorMod(z, 4) == 0 ? paving.getLast() : decay.wear(paving.getFirst(), x, 0, z);
    }

    private String road(int x, int z, Kind kind, Lines.Hit<Street> line) {
        double roll = decay.roll(x, 1, z);
        double patch = decay.patch(x + 500, z);
        if (!decay.intact && patch < 0.12 + decay.plants * 0.22 + Mood.at(decay.damage, 0, -0.06, -0.03, 0, 0.08, 0.16, 0.25)) {
            return roll < decay.plants * 0.7 && !isBare() ? "grass_block" : roll < 0.8 ? "gravel" : earth();
        }
        boolean paved = !palette.road().equals("gray_concrete");
        boolean old = plan.districtAt(x, z) == CityPlan.District.OLD_CORE;
        if (kind == Kind.LANE && plan.city().isTown()) {
            // Nobody ever paved the back roads
            return roll < 0.45 ? "dirt_path" : roll < 0.75 ? "gravel" : "coarse_dirt";
        }
        if (kind == Kind.LANE || old && kind != Kind.HIGHWAY && kind != Kind.GRAND_AVENUE) {
            return decay.wear(palette.cobbles(), x, 1, z);
        }
        double across = line == null ? 99 : line.across();
        boolean own = line != null && line.segment().owner().kind() == kind;
        if (own && kind == Kind.GRAND_AVENUE && Math.abs(across) < 2.5) {
            return Math.abs(across) < 1.6 ? "grass_block" : palette.foundation();
        }
        if (own && roll > Mood.at(decay.damage, -1, 0.04, 0.1, 0.18, 0.3, 0.5, 0.75) && !crossing(x, z, line)) {
            boolean dash = Math.floorMod((int) line.along(), 9) < 4;
            boolean wide = kind.width >= Kind.AVENUE.width;
            double middle = kind == Kind.GRAND_AVENUE ? 7 : wide ? 3 : 0;
            if (dash && Math.abs(Math.abs(across) - middle) < 0.5) {
                return "white_concrete";
            }
            if (wide && kind != Kind.GRAND_AVENUE && Math.abs(across) < 0.6) {
                return "yellow_concrete";
            }
        }
        if (paved) {
            return decay.wear(palette.road(), x, 1, z);
        }
        if (decay.damage >= Mood.SHATTERED && roll >= 0.19) {
            return decay.wear("gray_concrete", x, 1, z);
        }
        return decay.intact ? "gray_concrete" : roll < 0.10 ? "gray_concrete_powder" : roll < 0.16 ? "cyan_terracotta" : roll < 0.19 ? "tuff" : "gray_concrete";
    }

    /** True where another street passes, so that lane markings stop at junctions. */
    private boolean crossing(int x, int z, Lines.Hit<Street> line) {
        for (Lines.Segment<Street> other : site.streets.near(x + 0.5, z + 0.5)) {
            if (other.owner() != line.segment().owner()
                    && Math.abs(Lines.hit(other, x + 0.5, z + 0.5).across()) < other.owner().kind().width / 2.0 + 1) {
                return true;
            }
        }
        return false;
    }

    private String slabOf(String block) {
        return switch (block) {
            case "white_concrete", "yellow_concrete" -> block + "_slab";
            case "gray_concrete", "gray_concrete_powder", "cyan_terracotta" -> "gray_concrete_slab";
            case "tuff" -> "tuff_slab";
            default -> block.equals(palette.road()) ? Dress.slab(block) : palette.cobblesSlab();
        };
    }

    private void bridge(int x, int z, int deck, Kind kind, Lines.Hit<Street> line) {
        canvas.set(x, deck - 1, z, palette.foundation());
        for (int y = deck - 2; y >= sea; y--) {
            canvas.set(x, y, z, AIR);
        }
        if (line != null && Math.floorMod((int) Math.floor(line.along()), 18) < 3 && Math.abs(line.across()) < line.segment().owner().kind().width / 2.0) {
            for (int y = deck - 2; y > deck - 60 && !canvas.isSolid(x, y, z); y--) {
                canvas.set(x, y, z, palette.foundation());
            }
        }
        if (kind == null && edge(x, z)) {
            canvas.set(x, deck + 1, z, palette.foundation());
            canvas.set(x, deck + 2, z, "iron_bars");
        }
    }

    private boolean edge(int x, int z) {
        for (int[] side : SIDES) {
            if (lots.roadAt(x + side[0], z + side[1]) == null && !lots.isPavement(x + side[0], z + side[1])) {
                return true;
            }
        }
        return false;
    }

    private void canal(int x, int z) {
        int surface = canvas.surface(x, z);
        int bed = sea - 4;
        fill(x, z, bed, "clay");
        if (decay.patch(x, z) > 0.6) {
            canvas.set(x, bed, z, "gravel");
        }
        int level = (int) Math.round(site.ground.level(x, z));
        for (int y = bed + 1; y < Math.max(surface, level + 2); y++) {
            canvas.set(x, y, z, y < sea ? "water" : AIR);
        }
        // Lining, so that the banks are walls and not dirt
        for (int[] side : SIDES) {
            if (lots.roadAt(x + side[0], z + side[1]) != Kind.CANAL) {
                canvas.set(x, bed, z, palette.foundation());
            }
        }
    }

    // ---- Lots

    private void house(int x, int z, Building building) {
        int surface = canvas.surface(x, z);
        fill(x, z, building.floor - 2, building.foundation());
        String below = null;
        int top = Math.max(building.top(), surface);
        for (int y = building.floor - 1; y < top; y++) {
            String block = y < building.top() ? building.blockAt(x, y, z) : AIR;
            String own = site.survivors() == null || y > building.floor + 1 ? null : site.survivors().at(x, y, z);
            if (own != null) {
                Designed.put(canvas, x, y, z, own);
                below = null;
                continue;
            }
            if (block == null || block.equals(AIR)) {
                String filling = indoors(x, y, z, below);
                canvas.set(x, y, z, filling);
                below = Decay.isFloor(filling) ? filling : null;
            } else if (block.startsWith(Building.LOOT)) {
                canvas.container(x, y, z, "chest", block.substring(Building.LOOT.length()));
                below = null;
            } else {
                canvas.set(x, y, z, block);
                below = Decay.isFloor(block) ? block : null;
            }
        }
    }

    private void designed(int x, int z, Designed building) {
        int ground = building.floor() - 1;
        boolean monument = !lots.isBuilt(x, z);
        boolean edge = !lots.isBuilt(x + 1, z) || !lots.isBuilt(x - 1, z) || !lots.isBuilt(x, z + 1) || !lots.isBuilt(x, z - 1);
        fill(x, z, ground, edge ? palette.foundation() : "dirt");
        boolean open = building.isOpen(x, z);
        String below = null;
        for (int y = building.bottom(); y < Math.max(building.top(), canvas.surface(x, z)); y++) {
            String block = y < building.top() ? building.blockAt(x, y, z) : AIR;
            if (block == null) {
                if (y == ground) {
                    canvas.set(x, y, z, monument ? decay.wear(palette.paving().getFirst(), x, y, z) : ground < sea ? "dirt" : "grass_block");
                } else if (y > ground && y >= sea && y < canvas.surface(x, z)) {
                    // A hill that stood where nobody drew anything
                    canvas.set(x, y, z, AIR);
                }
                continue;
            }
            if (block.startsWith(Building.LOOT) || block.startsWith(Design.LIFE)) {
                Designed.put(canvas, x, y, z, block);
                below = null;
                continue;
            }
            if (block.equals("grass_block")) {
                String top = canvas.topBlock(x, z);
                block = top.endsWith("sand") || top.equals("podzol") || top.equals("mycelium") ? top : block;
            }
            boolean empty = block.equals(AIR) && !(open && y == ground + 1);
            String filling = empty ? indoors(x, y, z, below) : block;
            if (empty) {
                canvas.set(x, y, z, filling);
            } else {
                canvas.place(x, y, z, filling);
            }
            below = Decay.isFloor(filling) ? filling : null;
        }
        if (open && !AIR.equals(building.blockAt(x, ground, z))) {
            settle(x, z, ground + 1, 0, 1);
        }
    }

    /** What drifted, dripped or flowed into an empty space, given the full block under it if there is one. */
    private String indoors(int x, int y, int z, String below) {
        if (y < sea) {
            return "water";
        }
        if (below == null) {
            return AIR;
        }
        double roll = decay.roll(x, y, z);
        double patch = decay.patch(x + y * 3, z - y * 2);
        double less = Mood.at(decay.damage, 0, 0.35, 0.7, 1, 1, 1, 1);
        return switch (decay.ending) {
            case "sand" -> patch > 0.6 && roll < 0.5 * less ? "sand" : AIR;
            case "freeze" -> patch > 0.88 - 0.3 * less ? "snow[layers=" + (1 + (int) (roll * 3)) + "]" : AIR;
            case "overgrown" -> patch > 0.55 && roll < 0.4 * less ? "moss_carpet" : AIR;
            default -> AIR;
        };
    }

    private void openLot(int x, int z, int y, Lot lot) {
        double roll = decay.roll(x, 5, z);
        switch (lot.use()) {
            case PARK, PLAZA -> {
                Designed monument = site.monument(lot);
                if (monument != null && monument.covers(x, z)) {
                    designed(x, z, monument);
                } else if (lot.use() == Lot.Use.PLAZA) {
                    square(x, z, y, roll);
                } else {
                    park(x, z, y, lot, monument == null ? 0 : monument.design.size, roll);
                }
            }
            case FIELD -> field(x, z, y, lot, roll);
            case YARD, WAREHOUSE -> {
                boolean industrial = lot.district() == CityPlan.District.INDUSTRIAL;
                if (industrial || decay.patch(x, z) > 0.45) {
                    canvas.set(x, y - 1, z, roll < 0.5 ? "gravel" : roll < 0.8 ? "coarse_dirt" : palette.cobbles());
                }
                String fence = lot.use() == Lot.Use.YARD && hasFence(x, z, 0.42)
                        ? fence(x, z, lot, industrial ? "iron_bars" : palette.wood() + "_fence") : null;
                if (fence != null) {
                    canvas.set(x, y, z, fence);
                } else if (industrial && Rand.roll(site.seed, Math.floorDiv(x, 3), 9, Math.floorDiv(z, 3)) < 0.06) {
                    boolean container = Rand.roll(site.seed, Math.floorDiv(x, 3), 8, Math.floorDiv(z, 3)) < 0.5;
                    canvas.set(x, y, z, container ? "barrel" : "cut_copper");
                    canvas.set(x, y + 1, z, container && roll < 0.5 ? "barrel" : AIR);
                } else {
                    settle(x, z, y, 0, 1);
                }
            }
            default -> {
                Structure building = site.structure(lot);
                String fence = lot.use() == Lot.Use.HOUSE && hasFence(x, z, 0.4)
                        ? fence(x, z, lot, lot.minX() % 3 == 0 ? palette.wood() + "_leaves[persistent=true]" : palette.wood() + "_fence") : null;
                if (building != null && building.isPath(x, z)) {
                    canvas.set(x, y - 1, z, lot.use() == Lot.Use.LANDMARK ? palette.paving().getFirst() : palette.cobbles());
                    settle(x, z, y, 0, 0.3);
                } else if (fence != null) {
                    canvas.set(x, y, z, fence);
                } else {
                    settle(x, z, y, 0, 1.2);
                }
            }
        }
    }

    /** Crops in rows, a pasture or an orchard, inside a fence. What grows there depends on the town and its climate. */
    private void field(int x, int z, int y, Lot lot, double roll) {
        String fence = hasFence(x, z, 0.45) ? fence(x, z, lot, palette.wood() + "_fence") : null;
        if (fence != null) {
            canvas.set(x, y, z, fence);
            return;
        }
        Rand rand = Rand.at(site.seed, "field", lot.minX(), lot.minZ());
        boolean pasture = rand.chance(Math.max(site.identity.purpose().value("pasture", 0.15), plan.city().site().moisture() < 0.25 ? 0.9 : 0));
        String crop = CROPS[rand.nextInt(CROPS.length)];
        boolean alongX = rand.chance(0.5);
        boolean orchard = rand.chance(0.12);
        int row = alongX ? z - lot.minZ() : x - lot.minX();
        int across = alongX ? x - lot.minX() : z - lot.minZ();
        boolean edge = boundary(x, z, lot);
        // Wild patches spread from the corners of whatever is left
        boolean wild = !decay.intact && decay.patch(x * 0.6, z * 0.6) < 0.3 + decay.plants * 0.5;
        if (pasture || orchard) {
            if (orchard && row % 6 == 3 && across % 6 == 3) {
                bush(x, z, y);
            } else if (pasture && !orchard && roll < 0.0025) {
                canvas.set(x, y, z, "hay_block");
            } else if (pasture && decay.intact ? roll < 0.12 : roll < 0.3) {
                canvas.set(x, y, z, "short_grass");
            }
            return;
        }
        if (edge || row % 9 == 4 || wild) {
            canvas.set(x, y - 1, z, wild || edge ? roll < 0.3 && wild ? "coarse_dirt" : "grass_block" : "dirt_path");
            if (wild || edge) {
                settle(x, z, y, 0, 1.8);
            }
            return;
        }
        if (decay.drifts > 0 || decay.soot > 0.5) {
            canvas.set(x, y - 1, z, row % 2 == 0 ? "coarse_dirt" : "dirt");
            settle(x, z, y, 0, 0.4);
            return;
        }
        if (crop.equals("pumpkin") || crop.equals("melon")) {
            canvas.set(x, y - 1, z, row % 2 == 0 ? "coarse_dirt" : "grass_block");
            if (roll < 0.13) {
                canvas.set(x, y, z, crop);
            } else if (roll < 0.3) {
                canvas.set(x, y, z, "short_grass");
            }
            return;
        }
        boolean gone = roll > Mood.at(decay.damage, 2, 0.9, 0.82, 0.72, 0.6, 0.45, 0.3);
        if (gone) {
            canvas.set(x, y - 1, z, "coarse_dirt");
            return;
        }
        // Dry earth stays a field for as long as something grows on it
        canvas.set(x, y - 1, z, "farmland[moisture=" + (decay.intact ? 7 : 0) + "]");
        int most = crop.equals("beetroots") ? 3 : 7;
        canvas.set(x, y, z, crop + "[age=" + (decay.intact ? most : (int) (most * (0.45 + roll * 0.75))) + "]");
    }

    /** A small fruit tree. */
    private void bush(int x, int z, int y) {
        canvas.set(x, y - 1, z, "rooted_dirt");
        canvas.set(x, y, z, palette.wood() + "_log");
        canvas.set(x, y + 1, z, palette.wood() + "_log");
        for (int i = 2; i < 4; i++) {
            canvas.set(x, y + i, z, palette.wood() + "_leaves[persistent=true]");
        }
    }

    /** The main square: rings of paving around the middle, with a few benches. */
    private void square(int x, int z, int y, double roll) {
        double dx = x - plan.city().x();
        double dz = z - plan.city().z();
        double centre = Math.hypot(dx, dz);
        List<String> paving = palette.paving();
        boolean weeds = decay.patch(x, z) < decay.plants * 0.3;
        canvas.set(x, y - 1, z, weeds ? roll < 0.6 ? "grass_block" : "coarse_dirt"
                : Math.floorMod((int) Math.round(centre), 4) == 1 ? paving.getLast() : decay.wear(paving.getFirst(), x, 0, z));
        boolean bench = Math.abs(centre - 10.4) < 0.7 && Math.abs(Math.abs(dx) - Math.abs(dz)) <= 1;
        if (bench) {
            canvas.set(x, y, z, palette.wood() + "_stairs[facing=" + (dz > 0 ? "south" : "north") + "]");
        } else {
            settle(x, z, y, 0, weeds ? 1 : 0.2);
        }
    }

    /**
     * Two paths crossing at a monument or a fountain, with trees in the quarters between them.
     *
     * @param monument  how wide the monument is, or 0
     */
    private void park(int x, int z, int y, Lot lot, int monument, double roll) {
        int middleX = (lot.minX() + lot.maxX()) / 2;
        int middleZ = (lot.minZ() + lot.maxZ()) / 2;
        double centre = Math.hypot(x - middleX, z - middleZ);
        if (monument == 0 && centre < 4.5) {
            if (centre > 3.4) {
                canvas.set(x, y, z, palette.foundation());
            } else {
                canvas.set(x, y - 1, z, centre < 1 ? palette.foundation() : "clay");
                canvas.set(x, y, z, centre < 1 ? palette.foundation() : decay.intact || decay.roll(lot.minX(), 0, lot.minZ()) < 0.5 ? "water" : "coarse_dirt");
                if (centre < 1) {
                    canvas.set(x, y + 1, z, palette.foundation());
                    canvas.set(x, y + 2, z, palette.pavingSlab());
                }
            }
            return;
        }
        if (monument > 0 && Math.max(Math.abs(x - middleX), Math.abs(z - middleZ)) <= monument / 2 + 1) {
            canvas.set(x, y - 1, z, decay.wear(palette.paving().getFirst(), x, 0, z));
            return;
        }
        if (centre < Math.max(7, monument * 0.75 + 1) || Math.abs(x - middleX) <= 1 || Math.abs(z - middleZ) <= 1) {
            canvas.set(x, y - 1, z, decay.patch(x, z) < decay.plants * 0.5 ? "grass_block" : "dirt_path");
            return;
        }
        canvas.set(x, y - 1, z, "grass_block");
        settle(x, z, y, 0, 1.6);
    }

    /** @param usual  how much of it is missing in an ordinary ruin, on the scale of {@link Decay#patch} */
    private boolean hasFence(int x, int z, double usual) {
        return decay.patch(z, x) > usual + Mood.at(decay.damage, -9, -0.2, -0.1, 0, 0.15, 0.3, 0.45);
    }

    private boolean boundary(int x, int z, Lot lot) {
        for (int[] side : SIDES) {
            if (lots.lotAt(x + side[0], z + side[1]) != lot) {
                return true;
            }
        }
        return false;
    }

    /**
     * What a yard or garden puts around itself here, or null for nothing. Neighbours share one fence, with a gate in the
     * middle, so that every yard can be reached.
     *
     * @param block  the fence or hedge itself
     */
    private String fence(int x, int z, Lot lot, String block) {
        String result = null;
        for (int[] side : SIDES) {
            int nx = x + side[0];
            int nz = z + side[1];
            Lot other = lots.lotAt(nx, nz);
            if (other == lot || lots.isBuilt(nx, nz) || other != null && isFenced(other) && !isFirst(lot, other)) {
                continue;
            }
            int fromMiddle = Math.abs(side[0] == 0 ? x - (lot.minX() + lot.maxX()) / 2 : z - (lot.minZ() + lot.maxZ()) / 2);
            // The way to a front door already leads through the hedge
            boolean gate = other != null || lot.use() == Lot.Use.YARD || lot.use() == Lot.Use.FIELD;
            if (gate && block.endsWith("_fence") && fromMiddle == 0) {
                return palette.wood() + "_fence_gate[facing=" + (side[0] == 0 ? "north" : "east") + "]";
            }
            if (gate && !block.endsWith("_fence") && fromMiddle <= 1) {
                return AIR;
            }
            result = block;
        }
        return result;
    }

    private static boolean isFenced(Lot lot) {
        return lot.use() == Lot.Use.YARD || lot.use() == Lot.Use.HOUSE || lot.use() == Lot.Use.FIELD;
    }

    /** Settles which of two neighbours puts up the fence between them. */
    private static boolean isFirst(Lot lot, Lot other) {
        return lot.minX() != other.minX() ? lot.minX() < other.minX() : lot.minZ() < other.minZ();
    }

    // ---- What came afterwards

    /** Plants, sand, snow and vines on whatever is at y - 1. {@code raised} is 1 if that block is only a slab. */
    private void settle(int x, int z, int y, int raised, double plants) {
        if (y < sea || decay.intact) {
            return;
        }
        if (decay.damage >= Mood.SHATTERED && (debris(x, z, y, raised) || raised == 0 && scorched(x, z, y, plants))) {
            return;
        }
        double roll = decay.roll(x, 6, z);
        double shelter = shelter(x, z);
        if (decay.drifts > 0) {
            // Drifts lean against walls and run in long low waves elsewhere
            double depth = (decay.patch(x * 0.35, z * 0.35) - 0.42 + shelter * 0.5) * decay.drifts;
            boolean sand = decay.ending.equals("sand");
            int layers = (int) Math.round(Math.max(sand ? 0 : 0.12, depth) * 8);
            if (raised == 1 && layers > 0) {
                canvas.set(x, y - 1, z, sand ? "sand" : "snow_block");
            }
            for (int i = 0; i < layers / 8; i++) {
                canvas.set(x, y + i, z, sand ? "sand" : "snow_block");
            }
            if (!sand && layers % 8 > 0) {
                canvas.set(x, y + layers / 8, z, "snow[layers=" + layers % 8 + "]");
            } else if (sand && roll < 0.008) {
                canvas.set(x, y + layers / 8, z, "dead_bush");
                canvas.set(x, y + layers / 8 - 1, z, "sand");
            }
            return;
        }
        vines(x, z, y);
        if (raised == 1) {
            return;
        }
        if (roll < decay.plants * 0.4 * plants) {
            canvas.set(x, y - 1, z, "grass_block");
            canvas.set(x, y, z, roll < decay.plants * 0.05 * plants ? "bush" : roll < decay.plants * 0.1 * plants ? "fern" : "short_grass");
        } else if (roll > 1 - 0.05 * (0.4 + shelter)) {
            canvas.set(x, y, z, roll > 0.99 ? palette.cobblesSlab() : "leaf_litter[segment_amount=" + (1 + (int) (roll * 10000) % 4) + "]");
        }
    }

    /** What rolled off the heaps beside this. Low enough to climb, and it never reaches the other side of a street. */
    private boolean debris(int x, int z, int y, int raised) {
        int reach = decay.damage == Mood.RUBBLE ? 3 : 2;
        int closest = reach + 1;
        for (int distance = 1; distance <= reach && closest > reach; distance++) {
            for (int[] side : SIDES) {
                int nx = x + side[0] * distance;
                int nz = z + side[1] * distance;
                if (lots.isBuilt(nx, nz) && site.structure(lots.lotAt(nx, nz)) instanceof Structure building && building.isHeap()) {
                    closest = distance;
                    break;
                }
            }
        }
        double height = (1 - (closest - 1.0) / reach) * (0.3 + decay.patch(x * 1.5 - 40, z * 1.5 + 75) * 3) - 0.35 + decay.roll(x, 32, z) * 0.5;
        int halves = closest > reach ? 0 : (int) Math.round(Math.min(2, height) * 2);
        if (halves <= 0) {
            return false;
        }
        if (raised == 1) {
            canvas.set(x, y - 1, z, palette.cobbles());
        }
        for (int i = 0; i < halves / 2; i++) {
            double roll = decay.roll(x, 33 + i, z);
            canvas.set(x, y + i, z, decay.wear(roll < 0.45 ? "gravel" : roll < 0.75 ? palette.cobbles() : palette.foundation(), x, y + i, z));
        }
        if (halves % 2 == 1) {
            canvas.set(x, y + halves / 2, z, decay.roll(x, 35, z) < 0.6 ? palette.cobblesSlab() : "blackstone_slab");
        }
        return true;
    }

    /** Burned earth, on which nothing has grown again yet. */
    private boolean scorched(int x, int z, int y, double plants) {
        if (plants < 1 || decay.drifts > 0 || decay.patch(x * 0.7 + 300, z * 0.7) < (decay.damage == Mood.RUBBLE ? 0.25 : 0.58)) {
            return false;
        }
        double roll = decay.roll(x, 34, z);
        canvas.set(x, y - 1, z, roll < 0.55 ? earth() : roll < 0.75 ? "gravel" : roll < 0.9 ? "blackstone" : "coal_block");
        return true;
    }

    /** From 0 in the open to 1 right beside a building. */
    private double shelter(int x, int z) {
        for (int distance = 1; distance <= 3; distance++) {
            for (int[] side : SIDES) {
                if (lots.isBuilt(x + side[0] * distance, z + side[1] * distance)) {
                    return 1 - (distance - 1) / 3.0;
                }
            }
        }
        return 0;
    }

    private void vines(int x, int z, int y) {
        for (int side = 0; side < 4 && decay.vines > 0; side++) {
            int wx = x + SIDES[side][0];
            int wz = z + SIDES[side][1];
            Structure building = lots.isBuilt(wx, wz) ? site.structure(lots.lotAt(wx, wz)) : null;
            if (building == null || decay.patch(x * 1.7, z * 1.7) < 1 - decay.vines) {
                continue;
            }
            int top = y + 3 + (int) (decay.roll(x, 7, z) * 26);
            for (int vy = top; vy > y; vy--) {
                if (building.isWall(wx, vy, wz)) {
                    canvas.set(x, vy, z, "vine[" + NAMES[side] + "=true]");
                }
            }
            return;
        }
    }
}
