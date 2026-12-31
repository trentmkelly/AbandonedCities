package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.SunkenCity;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Random;

/**
 * A city on the bed of the deep sea. Four avenues lead over the trenches to the island in the middle, where whatever powered
 * all of this still runs. Works on one chunk at a time, and everything in it depends only on the city and the position.
 */
final class SunkenSite {

    /** What the city is made of, the same for all of them. */
    record Stock(Map<String, Palette> palettes, Map<String, List<String>> worn, Map<String, List<Design>> designs) {
    }

    /** Something slender beside the streets. */
    private record Prop(int x, int z, Kind kind, int ground) {
        private enum Kind { LAMP, CRYSTAL }
    }

    /** Half the width of an avenue, and of the ring road. */
    private static final int AVENUE = 4;
    private static final int RING_ROAD = 180;
    /** Where the quieter streets of the inner ring run. */
    private static final int[] PROMENADES = {73, 104};
    /** Radius of the round places where streets meet. */
    private static final int CROSSING = 10;
    /** Half the width of the way for ships under the north and south avenues, and its height up to where the arch begins. */
    private static final int CANAL = 5;
    private static final int CANAL_HEIGHT = 6;
    /** Layers of masonry on the sides of the trenches. */
    private static final int LINING = 2;
    private static final int HOOP = 6;

    private final Basin basin;
    private final int sea;
    private final Stock stock;
    private final List<SunkenLot> lots = new ArrayList<>();
    private final List<SunkenWall> walls;
    private final List<Prop> props = new ArrayList<>();
    private final List<SunkenSpike> spikes;
    /** The middle of a round piece that is missing, together with half a house, or null. */
    private final int[] bite;

    SunkenSite(SunkenCity city, Stock stock, int sea, boolean intact) {
        this.basin = new Basin(city, intact);
        this.sea = sea;
        this.stock = stock;
        this.walls = List.of(new SunkenWall(basin, 48, 16, 9, "waxed_cut_copper", "waxed_chiseled_copper"),
                new SunkenWall(basin, 108, 12, 8, "smooth_stone", "light_gray_concrete"),
                new SunkenWall(basin, 208, 8, 10, "waxed_exposed_cut_copper", "waxed_exposed_chiseled_copper"));
        settle(Rand.at(city.luck(), "lots", 0, 0));
        this.bite = bite(Rand.at(city.luck(), "bite", 0, 0));
        furnish(Rand.at(city.luck(), "props", 0, 0));
        this.spikes = SunkenSpike.scatter(basin, Rand.at(city.luck(), "spikes", 0, 0));
    }

    List<SunkenLot> lots() {
        return lots;
    }

    // ---- Who builds where

    private void settle(Rand rand) {
        for (Design heart : pick("heart", 1, rand)) {
            lots.add(lot(heart, basin.x, basin.z, rand.nextInt(4), "white"));
        }
        // Two places in each quarter of the inner ring, with a house between them
        List<Design> temples = pick("inner", 8, rand);
        for (int i = 0; i < temples.size(); i++) {
            double angle = Math.toRadians(i % 4 * 90 + (i < 4 ? 22.5 : 67.5));
            // The front looks at the middle of the city
            add(temples.get(i), angle, 88, false, rand);
        }
        List<Design> homes = stock.designs.getOrDefault("home", List.of());
        List<Design> works = pick("outer", 8, rand);
        for (int i = 0; i < works.size(); i++) {
            double angle = Math.toRadians(i % 4 * 90 + (i < 4 ? 28 : 62) + rand.between(-4, 4));
            add(works.get(i), angle, RING_ROAD, rand.chance(0.5), rand);
        }
        // Monuments where the avenues cross the ring road
        List<Design> monuments = pick("crossing", 4, rand);
        for (int i = 0; i < 4 && !monuments.isEmpty(); i++) {
            add(monuments.get(i % monuments.size()), Math.toRadians(i * 90), RING_ROAD, false, rand);
        }
        if (homes.isEmpty()) {
            return;
        }
        List<Design> waiting = new ArrayList<>();
        for (int quarter = 0; quarter < 4; quarter++) {
            add(next(homes, waiting, rand), Math.toRadians(quarter * 90 + 45), 88, false, rand);
            for (int row : new int[]{164, 195}) {
                double first = 14.0 / row;
                int count = (int) ((Math.PI / 2 - first * 2) * row / 21.6);
                for (int i = 0; i <= count; i++) {
                    // Both rows look at the ring road between them
                    add(next(homes, waiting, rand), quarter * Math.PI / 2 + first + (Math.PI / 2 - first * 2) * i / count, row, row < RING_ROAD, rand);
                }
            }
        }
    }

    /** Chooses where the piece is missing: in the outer ring, half way between two avenues, where nothing else has happened. */
    private int[] bite(Rand rand) {
        Design house = SeaBed.house(stock);
        int first = rand.nextInt(4);
        int reach = (int) SeaBed.RADIUS + 1;
        for (int tries = 0; tries < 40 && house != null; tries++) {
            double angle = Math.toRadians((first + tries) * 90 + 45 + rand.between(-9, 9));
            double distance = rand.between(174, 186);
            int x = basin.x + (int) Math.round(Math.cos(angle) * distance);
            int z = basin.z + (int) Math.round(Math.sin(angle) * distance);
            SunkenLot rest = new SunkenLot(house, SeaBed.skin(stock), x + SeaBed.ASIDE, z, 0, Basin.Zone.OUTER_RING.height, basin, stock.worn);
            boolean spared = true;
            for (int dx = -reach; dx <= reach; dx += 2) {
                for (int dz = -reach; dz <= reach; dz += 2) {
                    spared &= !SeaBed.contains(dx, 0, dz) || Basin.zone(basin.distance(x + dx, z + dz)) == Basin.Zone.OUTER_RING && (basin.intact || basin.damage(x + dx, z + dz) == 0);
                }
            }
            if (spared && lots.stream().noneMatch(lot -> !lot.design.type.equals("home") && (lot.isWithin(x, z, reach) || lot.overlaps(rest, 1)))) {
                lots.removeIf(lot -> lot.overlaps(rest, 1) || lot.isWithin(x, z, reach));
                lots.add(rest);
                return basin.intact ? null : new int[]{x, rest.ground, z};
            }
        }
        return null;
    }

    int[] bite() {
        return bite;
    }

    /** Goes through all homes before any of them comes again. */
    private static Design next(List<Design> homes, List<Design> waiting, Rand rand) {
        if (waiting.isEmpty()) {
            waiting.addAll(homes);
            Collections.shuffle(waiting, new Random(rand.nextLong()));
        }
        return waiting.removeLast();
    }

    /** At most this many different designs of a kind. */
    private List<Design> pick(String type, int most, Rand rand) {
        List<Design> all = new ArrayList<>(stock.designs.getOrDefault(type, List.of()));
        Collections.shuffle(all, new Random(rand.nextLong()));
        return all.subList(0, Math.min(most, all.size()));
    }

    /** Builds here unless something else is in the way. */
    private void add(Design design, double angle, double distance, boolean outwards, Rand rand) {
        int x = basin.x + (int) Math.round(Math.cos(angle) * distance);
        int z = basin.z + (int) Math.round(Math.sin(angle) * distance);
        double dx = Math.cos(angle) * (outwards ? 1 : -1);
        double dz = Math.sin(angle) * (outwards ? 1 : -1);
        // Designs are drawn with their front to the south, and turn clockwise
        int turns = Math.abs(dz) >= Math.abs(dx) ? dz > 0 ? 0 : 2 : dx > 0 ? 3 : 1;
        double colour = rand.nextDouble();
        SunkenLot lot = lot(design, x, z, turns, colour < 0.56 ? "white" : colour < 0.8 ? "red" : "black");
        if (lots.stream().noneMatch(other -> lot.overlaps(other, 1))) {
            lots.add(lot);
        }
    }

    private SunkenLot lot(Design design, int x, int z, int turns, String stone) {
        Palette palette = stock.palettes.get(stone);
        Skin skin = new Skin(palette, Skin.walls(palette, Math.floorMod(x * 31 + z, 1 << 20)));
        return new SunkenLot(design, skin, x, z, turns, Basin.zone(basin.distance(x, z)).height, basin, stock.worn);
    }

    private void furnish(Rand rand) {
        for (double[] ring : new double[][]{{RING_ROAD - AVENUE - 1.5, 26}, {RING_ROAD + AVENUE + 1.5, 26}, {PROMENADES[0] + 3.5, 18}, {PROMENADES[1] - 3.5, 18}}) {
            int count = (int) (Math.PI * 2 * ring[0] / ring[1]);
            for (int i = 0; i < count; i++) {
                prop(Math.PI * 2 * (i + 0.5) / count, ring[0], Prop.Kind.LAMP);
            }
        }
        for (int i = 0; i < 70; i++) {
            prop(rand.between(0, Math.PI * 2), rand.chance(0.35) ? rand.between(78, 100) : rand.between(154, 204), Prop.Kind.CRYSTAL);
        }
    }

    private void prop(double angle, double distance, Prop.Kind kind) {
        int x = basin.x + (int) Math.round(Math.cos(angle) * distance);
        int z = basin.z + (int) Math.round(Math.sin(angle) * distance);
        boolean street = isStreet(x, z) || basin.beside(x, z) <= AVENUE + 1;
        if (!street && basin.damage(x, z) < 0.15 && lots.stream().noneMatch(lot -> lot.contains(x, z) || lot.contains(x + 1, z) || lot.contains(x - 1, z) || lot.contains(x, z + 1) || lot.contains(x, z - 1))) {
            props.add(new Prop(x, z, kind, Basin.zone(basin.distance(x, z)).height));
        }
    }

    // ---- Building

    void build(Canvas canvas) {
        List<SunkenLot> here = lots.stream().filter(lot -> lot.minX <= canvas.minX() + 15 && lot.minZ <= canvas.minZ() + 15
                && lot.minX + lot.design.size > canvas.minX() && lot.minZ + lot.design.size > canvas.minZ()).toList();
        for (int x = canvas.minX(); x < canvas.minX() + 16; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                double distance = basin.distance(x, z);
                Basin.Zone zone = Basin.zone(distance);
                if (zone != null) {
                    ground(canvas, x, z, distance, zone, here);
                    if (zone.isLand() || zone == Basin.Zone.FIRST_TRENCH || zone == Basin.Zone.SECOND_TRENCH || distance < 236) {
                        bridge(canvas, x, z, zone);
                    }
                }
            }
        }
        walls.forEach(wall -> wall.build(canvas));
        spikes.forEach(spike -> spike.build(canvas));
        for (SunkenLot lot : here) {
            build(canvas, lot);
        }
        for (Prop prop : props) {
            if (Math.abs(prop.x - canvas.minX() - 8) < 12 && Math.abs(prop.z - canvas.minZ() - 8) < 12) {
                build(canvas, prop);
            }
        }
        for (int x = canvas.minX(); x < canvas.minX() + 16 && bite != null; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                for (int up = -14; up <= 14 && Math.abs(x - bite[0]) <= 14 && Math.abs(z - bite[2]) <= 14; up++) {
                    if (SeaBed.contains(x - bite[0], up, z - bite[2]) && bite[1] + up < sea) {
                        canvas.set(x, bite[1] + up, z, Drowned.WATER);
                    }
                }
            }
        }
    }

    private void ground(Canvas canvas, int x, int z, double distance, Basin.Zone zone, List<SunkenLot> here) {
        int before = canvas.surface(x, z) - 1;
        int ground = basin.ground(x, z, before);
        double damage = basin.damage(x, z);
        int arch = zone.isLand() ? canal(x, z) : 0;
        int edge = zone.isLand() ? (int) Math.min(zone.from == 0 ? 99 : distance - zone.from, zone.to - distance) : 99;
        int alcove = zone.isLand() && arch == 0 ? alcove(x, z, distance, zone) : 0;
        for (int y = Math.max(ground + 1, before - 90); y <= Math.min(before, sea - 1); y++) {
            canvas.set(x, y, z, Drowned.WATER);
        }
        int bottom = Basin.FLOOR - 4;
        for (int y = Math.max(ground, before > ground ? ground : before); y >= Math.min(bottom, ground - 4); y--) {
            int up = y - Basin.FLOOR;
            if (arch > 0 && up > 0 && up <= arch || alcove > 0 && up > 0 && up <= alcove) {
                canvas.set(x, y, z, Drowned.WATER);
            } else if (y == ground) {
                canvas.set(x, y, z, cover(x, z, zone, distance, damage, canvas.topBlock(x, z)));
            } else if (arch > 0 && up > arch && up <= arch + 2 || arch > 0 && up == 0) {
                // The lining of the canal, with a band of light every now and then
                boolean band = Math.floorMod(basin.along(x, z), 12) == 0;
                canvas.set(x, y, z, band && up == arch + 1 ? "sea_lantern" : band ? "waxed_cut_copper" : "dark_prismarine");
            } else if (edge < LINING && y < ground && damage < 0.4) {
                canvas.set(x, y, z, facing(x, y, z, distance, zone));
            } else if (alcove > 0 && up == alcove + 1) {
                canvas.set(x, y, z, basin.roll(x, 5, z) < 0.12 ? "sea_lantern" : "dark_prismarine");
            } else if (y > ground - 4 || !canvas.isSolid(x, y, z)) {
                canvas.set(x, y, z, rock(x, y, z, zone));
            }
        }
        if (!basin.intact && !zone.isLand()) {
            grow(canvas, x, ground + 1, z, zone == Basin.Zone.SLOPE ? 0.16 : 0.4);
        } else if (zone.isLand() && !isStreet(x, z) && basin.beside(x, z) > AVENUE && here.stream().noneMatch(lot -> lot.contains(x, z)) && edge > 4) {
            grow(canvas, x, ground + 1, z, basin.intact ? 0.25 : 0.7);
        }
        if (alcove > 0 && up(x, z, distance, zone) && basin.roll(x, 9, z) < 0.5) {
            canvas.container(x, Basin.FLOOR + 1, z, "chest[facing=north,waterlogged=true]", "deep/workshop");
        }
    }

    private String rock(int x, int y, int z, Basin.Zone zone) {
        double roll = basin.roll(x, y, z);
        return zone == Basin.Zone.SLOPE ? y < 0 ? "deepslate" : roll < 0.08 ? "andesite" : "stone" : y < 0 ? "deepslate" : roll < 0.3 ? "prismarine" : "stone";
    }

    /** The masonry on the sides of the trenches: courses, piers and thin lines of light. */
    private String facing(int x, int y, int z, double distance, Basin.Zone zone) {
        double angle = Math.atan2(z - basin.z, x - basin.x);
        int piers = (int) (distance * Math.PI * 2 / 11);
        double pier = Math.abs(Math.IEEEremainder(angle / (Math.PI * 2) * piers, 1)) * 11;
        int down = zone.height - y;
        if (down == 3) {
            return "waxed_cut_copper";
        }
        if (pier < 1.1) {
            return down % 7 == 5 ? "sea_lantern" : "polished_calcite";
        }
        return down < 3 ? "polished_calcite" : down % 7 == 0 ? "dark_prismarine" : !basin.intact && basin.roll(x, y, z) < 0.12 ? "prismarine" : "prismarine_bricks";
    }

    /** Height of the canal at this place, or 0. */
    private int canal(int x, int z) {
        int off = Math.abs(x - basin.x);
        return off > CANAL ? 0 : CANAL_HEIGHT + (int) Math.round(Math.sqrt((CANAL + 0.6) * (CANAL + 0.6) - off * off)) - 1;
    }

    /** Height of a dock cut into the rock beside the second trench, or 0. */
    private int alcove(int x, int z, double distance, Basin.Zone zone) {
        double deep = zone == Basin.Zone.OUTER_RING ? distance - zone.from : zone == Basin.Zone.INNER_RING ? zone.to - distance : 99;
        if (deep > 13) {
            return 0;
        }
        double off = dock(x, z, distance);
        return off > 4.2 ? 0 : 5 + (int) Math.round(Math.sqrt(4.7 * 4.7 - off * off) * 0.7);
    }

    /** Distance from the middle of the closest dock, sideways. */
    private double dock(int x, int z, double distance) {
        double each = Math.toRadians(15);
        return Math.abs(Math.IEEEremainder(Math.atan2(z - basin.z, x - basin.x) - each / 2, each)) * distance;
    }

    /** True for the one place at the back of a dock where somebody left a chest. */
    private boolean up(int x, int z, double distance, Basin.Zone zone) {
        double deep = zone == Basin.Zone.OUTER_RING ? distance - zone.from : zone.to - distance;
        int number = (int) Math.floor(Math.toDegrees(Math.atan2(z - basin.z, x - basin.x)) / 15);
        double angle = Math.toRadians(number * 15 + 7.5);
        double at = zone == Basin.Zone.OUTER_RING ? zone.from + 11 : zone.to - 11;
        return deep > 9 && x == basin.x + (int) Math.round(Math.cos(angle) * at) && z == basin.z + (int) Math.round(Math.sin(angle) * at);
    }

    private boolean isStreet(int x, int z) {
        double distance = basin.distance(x, z);
        return Math.abs(distance - RING_ROAD) <= AVENUE + 0.3 || Math.abs(distance - PROMENADES[0]) <= 2.3 || Math.abs(distance - PROMENADES[1]) <= 2.3
                || crossing(x, z) <= CROSSING;
    }

    /** Distance from the middle of the closest place where an avenue crosses the ring road. */
    private double crossing(int x, int z) {
        return Math.hypot(basin.beside(x, z), basin.along(x, z) - RING_ROAD);
    }

    /** What lies on top of the ground. */
    private String cover(int x, int z, Basin.Zone zone, double distance, double damage, String natural) {
        double roll = basin.roll(x, 0, z);
        double patch = basin.patch(x, z);
        if (damage > 0.2 && zone != Basin.Zone.SLOPE) {
            return basin.crack(x, z, damage) > 9 ? roll < 0.22 ? "magma_block" : "obsidian"
                    : patch > 0.7 ? roll < 0.8 ? "amethyst_block" : "calcite" : patch > 0.46 ? roll < 0.85 ? "smooth_basalt" : "calcite" : roll < 0.15 ? "gravel" : "cobbled_deepslate";
        }
        if (!zone.isLand()) {
            double wide = basin.area(x, z) + (roll - 0.5) * 0.12;
            // Towards the edge the bed of the sea is as it always was
            if (zone == Basin.Zone.SLOPE && (distance - zone.from) / (zone.to - zone.from) + (wide - 0.5) * 0.5 > 0.72) {
                return natural;
            }
            return wide > 0.62 ? "gravel" : wide > 0.4 || zone != Basin.Zone.SLOPE ? patch > 0.78 ? "clay" : "sand" : patch > 0.6 ? "andesite" : "stone";
        }
        int beside = basin.beside(x, z);
        boolean avenue = beside <= AVENUE;
        if (!avenue && !isStreet(x, z)) {
            return !basin.intact && patch > 0.7 ? roll < 0.5 ? "gravel" : "clay" : patch < 0.24 && zone != Basin.Zone.ISLAND ? "prismarine" : "sand";
        }
        if (!basin.intact && patch > 0.66 && roll < 0.75) {
            return "sand";
        }
        double crossing = crossing(x, z);
        if (crossing <= CROSSING) {
            // Their three stones, ring within ring
            return switch ((int) (crossing / 1.7) % 4) {
                case 0 -> "polished_calcite";
                case 1 -> "red_nether_bricks";
                case 2 -> "polished_calcite";
                default -> "polished_blackstone";
            };
        }
        double off = avenue ? beside : Math.abs(distance - RING_ROAD) <= AVENUE + 0.3 ? Math.abs(distance - RING_ROAD)
                : Math.min(Math.abs(distance - PROMENADES[0]), Math.abs(distance - PROMENADES[1])) + 2;
        if (off < 0.6) {
            return "waxed_cut_copper";
        }
        if (off > AVENUE - 0.7) {
            boolean light = avenue ? basin.along(x, z) % 8 == 0 : roll < 0.07;
            return light ? "sea_lantern" : "polished_calcite";
        }
        return basin.intact || roll > 0.16 ? "prismarine_bricks" : roll < 0.08 ? "prismarine" : "dark_prismarine";
    }

    /** Seagrass, corals and the like on the ground. */
    private void grow(Canvas canvas, int x, int y, int z, double density) {
        double roll = basin.roll(x, 31, z) / density;
        double patch = basin.patch(x + 300, z);
        if (patch > 0.55 && roll < 0.36) {
            canvas.set(x, y, z, "seagrass");
        } else if (patch < 0.36 && roll < 0.2) {
            String kind = Drowned.CORAL.get((int) (basin.patch(x, z + 500) * 4.99));
            canvas.set(x, y, z, roll < 0.07 ? kind + "_coral_block" : roll < 0.14 ? kind + "_coral[waterlogged=true]" : kind + "_coral_fan[waterlogged=true]");
        } else if (roll > 1 - 0.012 && roll < 1) {
            canvas.set(x, y, z, "sea_pickle[pickles=3,waterlogged=true]");
        }
    }

    // ---- Bridges

    /** The avenues where they cross water, with hoops of light around them. */
    private void bridge(Canvas canvas, int x, int z, Basin.Zone zone) {
        int beside = basin.beside(x, z);
        int along = basin.along(x, z);
        Span span = span(along);
        if (span == null || beside > HOOP || basin.damage(x, z) > 0.3) {
            return;
        }
        double t = (along - span.from + 0.5) / (span.to - span.from);
        if (span.broken && !basin.intact && t > 0.3 + basin.roll(beside, 3, Math.abs(x - basin.x) == beside ? 1 : 2) * 0.16) {
            return;
        }
        int deck = (int) Math.round(span.high + (span.low - span.high) * t);
        if (beside <= AVENUE) {
            int under = 1 + (int) Math.round(9 * Math.pow(2 * t - 1, 4));
            for (int y = deck - under; y <= deck; y++) {
                canvas.set(x, y, z, y < deck ? beside == AVENUE ? "polished_calcite" : "smooth_quartz" : beside == 0 ? "waxed_cut_copper" : beside == AVENUE ? "polished_calcite" : "prismarine_bricks");
            }
            if (beside == AVENUE) {
                canvas.set(x, deck + 1, z, along % 10 == 5 ? "sea_lantern" : "waxed_copper_bars[waterlogged=true]");
            }
        }
        if (along % 10 == 0) {
            for (int y = deck - 3; y <= deck + HOOP + 3; y++) {
                double off = Math.hypot(beside, y - deck - 2);
                if (Math.abs(off - HOOP) < 0.55 && (beside > AVENUE || y > deck)) {
                    canvas.set(x, y, z, y == deck + 2 + HOOP || Math.floorMod(y, 3) == 0 ? "sea_lantern" : "waxed_copper_block");
                }
            }
        }
    }

    private record Span(int from, int to, int high, int low, boolean broken) {
    }

    private static final List<Span> SPANS = List.of(new Span(50, 70, 16, 12, false), new Span(110, 150, 12, 8, false), new Span(210, 246, 8, 6, true));

    private static Span span(int along) {
        for (Span span : SPANS) {
            if (along >= span.from - 1 && along <= span.to) {
                return span;
            }
        }
        return null;
    }

    // ---- Buildings and what grows on them

    private void build(Canvas canvas, SunkenLot lot) {
        for (int x = Math.max(lot.minX, canvas.minX()); x < Math.min(lot.minX + lot.design.size, canvas.minX() + 16); x++) {
            for (int z = Math.max(lot.minZ, canvas.minZ()); z < Math.min(lot.minZ + lot.design.size, canvas.minZ() + 16); z++) {
                String below = null;
                for (int y = lot.bottom(); y < lot.top(); y++) {
                    String block = lot.blockAt(x, y, z);
                    if (block == null) {
                        if (Drowned.isFull(below)) {
                            overgrow(canvas, x, y, z);
                        }
                        below = null;
                        continue;
                    }
                    if (block.startsWith(Building.LOOT)) {
                        String name = Skin.nameOf(block);
                        canvas.container(x, y, z, "chest" + block.substring(name.length()), name.substring(Building.LOOT.length()));
                    } else if (block.startsWith(Design.LIFE)) {
                        String[] parts = Skin.nameOf(block).split(":");
                        canvas.set(x, y, z, Drowned.WATER);
                        canvas.life(x, y, z, parts[1], parts[2]);
                    } else if (block.startsWith(Design.SOCKET)) {
                        canvas.set(x, y, z, "abandonedcities:crystal_socket[filled=true]");
                    } else {
                        canvas.set(x, y, z, block);
                    }
                    below = block;
                }
                if (Drowned.isFull(below) && lot.top() < sea - 2) {
                    overgrow(canvas, x, lot.top(), z);
                }
            }
        }
    }

    /** Corals on roofs and floors where something has settled, in patches. */
    private void overgrow(Canvas canvas, int x, int y, int z) {
        double roll = basin.roll(x, y, z);
        if (basin.intact || basin.patch(x + y * 3, z - 200) < 0.6 || roll > 0.4) {
            return;
        }
        String kind = Drowned.CORAL.get((int) (basin.patch(x, z + 500) * 4.99));
        canvas.set(x, y, z, roll < 0.14 ? kind + "_coral_fan[waterlogged=true]" : roll < 0.22 ? kind + "_coral[waterlogged=true]"
                : roll < 0.27 ? "sea_pickle[pickles=2,waterlogged=true]" : roll < 0.31 ? kind + "_coral_block" : Drowned.WATER);
    }

    private void build(Canvas canvas, Prop prop) {
        int y = prop.ground + 1;
        if (prop.kind == Prop.Kind.LAMP) {
            canvas.set(prop.x, y, prop.z, "waxed_cut_copper");
            for (int i = 1; i < 5; i++) {
                canvas.set(prop.x, y + i, prop.z, "polished_calcite_wall[up=true,waterlogged=true]");
            }
            canvas.set(prop.x, y + 5, prop.z, "sea_lantern");
            canvas.set(prop.x, y + 6, prop.z, "end_rod[facing=up]");
            return;
        }
        // A crystal as they grow here, taller in the middle
        double size = 1.2 + basin.roll(prop.x, 1, prop.z) * 1.1;
        boolean blue = basin.roll(prop.x, 2, prop.z) < 0.4;
        for (int dx = -2; dx <= 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                int tall = (int) Math.round((size - Math.hypot(dx, dz)) * 3.4 + basin.roll(prop.x + dx, 3, prop.z + dz) * 1.4);
                for (int i = 0; i < tall; i++) {
                    canvas.set(prop.x + dx, y + i, prop.z + dz, blue ? "blue_ice" : "amethyst_block");
                }
                if (tall > 0 && !blue && basin.roll(prop.x + dx, 4, prop.z + dz) < 0.6) {
                    canvas.set(prop.x + dx, y + tall, prop.z + dz, "amethyst_cluster[facing=up,waterlogged=true]");
                }
            }
        }
    }
}
