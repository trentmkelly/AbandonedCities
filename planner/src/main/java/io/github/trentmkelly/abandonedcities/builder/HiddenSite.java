package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Random;

/**
 * A city in a cavern deep underground, on terraces around a sun of its own. Works on one chunk at a time, and everything in it depends
 * only on the city, its mood and the position.
 */
public final class HiddenSite {

    /** What the city is made of, the same for all of them. */
    record Stock(Map<String, Palette> palettes, Map<String, List<String>> worn, Map<String, List<Design>> designs) {
    }

    /** A footbridge from the edge of the highest terrace to a building that hangs from the roof. */
    private record Bridge(double x1, double z1, double x2, double z2) {

        Lines.Hit<Bridge> hit(int x, int z) {
            return Lines.hit(new Lines.Segment<>(this, 0, x1, z1, x2, z2, 0), x + 0.5, z + 0.5);
        }
    }

    public static final int DISTRICTS = Hollow.DISTRICTS;
    /** Heights of the middle of the sun, and of the lake. */
    public static final int SUN = Lantern.Y;
    public static final int LAKE = Hollow.WATER;
    /** Below everything that was dug. */
    public static final int BOTTOM = -56;

    /** Width of the street along the lower edge of each terrace. */
    private static final double PROMENADE = 6;
    /** Which stone each district was built in. */
    private static final List<String> STONES = List.of("tuff", "clay", "rose");
    private static final String LIGHT = "light[level=15]";
    /** Distance between two lamps along a street. */
    private static final int LAMPS = 13;
    private static final int LOWEST = -55;
    /** The wells end above the deepest part of the lake. */
    private static final double WELL_DISTANCE = 28;

    final Hollow hollow;
    final Ruin ruin;
    final Lantern lantern;
    private final Mood mood;
    private final Stock stock;
    private final List<HiddenLot> lots = new ArrayList<>();
    private final List<Bridge> bridges = new ArrayList<>();
    private final List<int[]> lamps = new ArrayList<>();
    private final List<Growth> plants = new ArrayList<>();
    /** Shafts that let in air, each as x and z of its north-western corner. Whoever finds one above takes it for a well, and wonders about the light. */
    private final List<int[]> wells = new ArrayList<>();
    /** Where the gate leads out of the cavern, and its direction, or null if no design for it exists. */
    private HiddenLot gate;

    HiddenSite(HiddenCity city, Stock stock, Mood mood) {
        this.hollow = new Hollow(city);
        this.stock = stock;
        this.mood = mood;
        this.ruin = new Ruin(hollow, mood, Rand.at(city.luck(), "ruin", 0, 0));
        this.lantern = new Lantern(hollow, lights(mood, ruin.district, Rand.at(city.luck(), "lights", 0, 0)));
        for (int district : new int[]{0, 5, 3}) {
            wells.add(new int[]{at(hollow.facing(district), WELL_DISTANCE, true), at(hollow.facing(district), WELL_DISTANCE, false)});
        }
        settle(Rand.at(city.luck(), "lots", 0, 0));
        furnish(Rand.at(city.luck(), "props", 0, 0));
    }

    /** Which districts still had light when the last people left. */
    private static int lights(Mood mood, int fallen, Rand rand) {
        // The one to the right of the gate is always among them, so that newcomers see something
        if (!mood.recent()) {
            return 1;
        }
        if (mood.intact()) {
            return (1 << Hollow.DISTRICTS) - 1;
        }
        int other = rand.chance(0.5) ? 5 : 4;
        int lit = 1 | 1 << other | 1 << (fallen == 2 ? 3 : 1);
        return lit & ~(1 << fallen);
    }

    List<HiddenLot> lots() {
        return lots;
    }

    HiddenLot gate() {
        return gate;
    }

    // ---- Who builds where

    private void settle(Rand rand) {
        for (Design heart : pick("heart", 1, rand)) {
            lots.add(lot(heart, hollow.x, hollow.z, turnsTowards(hollow.gate), Hollow.height(0), false, "tuff"));
        }
        for (Design design : pick("gate", 1, rand)) {
            double distance = hollow.radius(hollow.gate) + design.size / 2.0 - 4;
            gate = lot(design, at(hollow.gate, distance, true), at(hollow.gate, distance, false), turnsTowards(hollow.gate + Math.PI),
                    Hollow.height(Hollow.TERRACES - 1), false, "tuff");
            lots.add(gate);
        }
        List<Design> hanging = pick("hanging", Hollow.DISTRICTS, rand);
        for (int i = 0; i < hanging.size(); i++) {
            double angle = hollow.facing(i) + rand.between(-0.1, 0.1);
            double distance = hollow.radius(angle) * rand.between(0.5, 0.58);
            HiddenLot lot = lot(hanging.get(i), at(angle, distance, true), at(angle, distance, false), turnsTowards(angle), Hollow.height(Hollow.TERRACES - 1), true, STONES.get(i % 3));
            lots.add(lot);
            span(lot);
        }
        // Great houses on the highest terrace, half of them cut into the rock behind
        spread(pick("great", 9, rand), Hollow.TERRACES - 1, 58, rand);
        spread(pick("work", 8, rand), 2, 62, rand);
        spread(pick("garden", 5, rand), 0, 34, rand);
        List<Design> homes = stock.designs.getOrDefault("home", List.of());
        List<Design> waiting = new ArrayList<>();
        for (int terrace = Hollow.TERRACES - 1; terrace > 0 && !homes.isEmpty(); terrace--) {
            double radius = Math.max(40, find(terrace, hollow.gate));
            // Fields lie between the houses of the lowest street
            double step = (terrace == 1 ? 34 : 3.5) / radius;
            for (double angle = 0; angle < Math.PI * 2; angle += step) {
                if (waiting.isEmpty()) {
                    waiting.addAll(homes);
                    Collections.shuffle(waiting, new Random(rand.nextLong()));
                }
                if (place(waiting.getLast(), hollow.gate + angle, terrace, rand)) {
                    waiting.removeLast();
                    angle += 13 / radius;
                }
            }
        }
        for (int district = 0; district < Hollow.DISTRICTS; district++) {
            if (!lantern.isLit(district)) {
                int here = district;
                List<HiddenLot> places = new ArrayList<>(lots.stream().filter(lot -> lot.district == here && lot != gate && !lot.design.type.equals("heart")).toList());
                Collections.shuffle(places, new Random(rand.nextLong()));
                // Somewhere the disaster has spared, with the way there, and in no ordinary home
                places.sort(Comparator.comparingDouble(lot -> (isSpared(lot) ? 0 : lot.hangs ? 40 : 2 + leastSpared(lot)) + (lot.design.type.equals("home") ? 1 : 0)));
                for (HiddenLot lot : places) {
                    if (lot.hide() && lot.secret() != null) {
                        break;
                    }
                }
            }
        }
    }

    /** Whether the building stands as it did, and people can still get to it. */
    private boolean isSpared(HiddenLot lot) {
        if (lot.hangs && !mood.intact()) {
            return false;
        }
        for (int dx = -4; dx <= lot.design.size + 4; dx += 4) {
            for (int dz = -4; dz <= lot.design.size + 4; dz += 4) {
                if (ruin.damage(lot.minX + dx, lot.minZ + dz) > 0) {
                    return false;
                }
            }
        }
        return true;
    }

    /** Orders buildings in a district where nothing was spared, those with the least damage first. Always 0 in ordinary ruins, whose crystals have to stay where they are. */
    private double leastSpared(HiddenLot lot) {
        double most = 0;
        for (int dx = -4; dx <= lot.design.size + 4 && mood.damage() > Mood.RUINED; dx += 4) {
            for (int dz = -4; dz <= lot.design.size + 4; dz += 4) {
                most = Math.max(most, ruin.damage(lot.minX + dx, lot.minZ + dz));
            }
        }
        return most * 20;
    }

    /** At most this many different designs of a kind. */
    private List<Design> pick(String type, int most, Rand rand) {
        List<Design> all = new ArrayList<>(stock.designs.getOrDefault(type, List.of()));
        Collections.shuffle(all, new Random(rand.nextLong()));
        return all.subList(0, Math.min(most, all.size()));
    }

    private int at(double angle, double distance, boolean x) {
        return x ? hollow.x + (int) Math.round(Math.cos(angle) * distance) : hollow.z + (int) Math.round(Math.sin(angle) * distance);
    }

    /** Designs are drawn with their front to the south, and turn clockwise. */
    private static int turnsTowards(double angle) {
        double dx = Math.cos(angle);
        double dz = Math.sin(angle);
        return Math.abs(dz) >= Math.abs(dx) ? dz > 0 ? 0 : 2 : dx > 0 ? 3 : 1;
    }

    /** Puts each of these somewhere on a terrace, spread around the whole of it. */
    private void spread(List<Design> designs, int terrace, int gap, Rand rand) {
        double start = rand.between(0, Math.PI * 2);
        for (int i = 0; i < designs.size(); i++) {
            double wish = start + i * Math.PI * 2 / designs.size();
            double radius = Math.max(30, find(terrace, wish));
            for (int tries = 0; tries < 90; tries++) {
                double off = (tries % 2 == 0 ? 1 : -1) * (tries / 2) * (gap / 30.0) / radius;
                if (place(designs.get(i), wish + off, terrace, rand)) {
                    break;
                }
            }
        }
    }

    /** Distance from the middle at which a terrace begins in this direction. */
    private double find(int terrace, double angle) {
        for (double distance = 20; distance < HiddenCity.REACH; distance += 0.5) {
            if (hollow.column(at(angle, distance, true), at(angle, distance, false)).terrace() >= terrace) {
                return distance;
            }
        }
        return HiddenCity.REACH;
    }

    /** Builds beside the street of a terrace, facing the sun, unless something is in the way. */
    private boolean place(Design design, double angle, int terrace, Rand rand) {
        double wide = design.size / 2.0 * (Math.abs(Math.cos(angle)) + Math.abs(Math.sin(angle)));
        double distance = terrace == 0 ? rand.between(40, 46) : find(terrace, angle) + PROMENADE + 0.5 + wide;
        int x = at(angle, distance, true);
        int z = at(angle, distance, false);
        int district = hollow.district(x, z);
        String stone = rand.chance(0.7) ? STONES.get(district % 3) : STONES.get(rand.nextInt(3));
        HiddenLot lot = lot(design, x, z, turnsTowards(angle + Math.PI), Hollow.height(terrace), false, stone);
        for (HiddenLot other : lots) {
            if (lot.overlaps(other, 2) && (!other.hangs || lot.top() + 2 > other.bottom())) {
                return false;
            }
        }
        for (int dx = -1; dx <= design.size; dx += 1) {
            for (int dz = -1; dz <= design.size; dz += 1) {
                if (dx > 0 && dz > 0 && dx < design.size - 1 && dz < design.size - 1) {
                    continue;
                }
                Hollow.Column column = hollow.column(lot.minX + dx, lot.minZ + dz);
                boolean street = terrace > 0 && column.terrace() <= terrace && (column.terrace() < terrace || column.fromEdge() < PROMENADE - 1);
                if (street || column.terrace() > terrace || hollow.besideStairway(lot.minX + dx, lot.minZ + dz) < Hollow.STAIRWAY + 1.5
                        || column.distance() > HiddenCity.REACH - 8 || terrace == 0 && column.distance() < 34.5) {
                    return false;
                }
            }
        }
        lots.add(lot);
        return true;
    }

    private HiddenLot lot(Design design, int x, int z, int turns, int ground, boolean hangs, String stone) {
        Palette palette = stock.palettes.get(stone);
        Skin skin = new Skin(palette, Skin.walls(palette, Math.floorMod(x * 31 + z, 1 << 20)));
        return new HiddenLot(design, skin, x, z, turns, ground, hangs, hollow, ruin, stock.worn);
    }

    private void span(HiddenLot lot) {
        int[] door = lot.doorstep();
        double angle = Math.atan2(door[1] - hollow.z, door[0] - hollow.x);
        for (double distance = Math.hypot(door[0] - hollow.x, door[1] - hollow.z); distance < HiddenCity.REACH; distance += 0.5) {
            Hollow.Column column = hollow.column(at(angle, distance, true), at(angle, distance, false));
            if (column.terrace() == Hollow.TERRACES - 1 && column.fromEdge() > 0.5) {
                bridges.add(new Bridge(door[0] + 0.5, door[1] + 0.5, at(angle, distance, true) + 0.5, at(angle, distance, false) + 0.5));
                return;
            }
        }
    }

    private void furnish(Rand rand) {
        for (int terrace = 1; terrace < Hollow.TERRACES; terrace++) {
            double radius = find(terrace, hollow.gate);
            int count = (int) (Math.PI * 2 * radius / LAMPS);
            for (int i = 0; i < count; i++) {
                double angle = Math.PI * 2 * (i + 0.5) / count;
                double distance = find(terrace, angle) + PROMENADE - 1;
                int x = at(angle, distance, true);
                int z = at(angle, distance, false);
                if (isFree(x, z) && hollow.column(x, z).terrace() == terrace) {
                    lamps.add(new int[]{x, z, Hollow.height(terrace)});
                }
            }
        }
        for (int i = 0; i < 420; i++) {
            double angle = rand.between(0, Math.PI * 2);
            boolean low = rand.chance(0.45);
            double distance = low ? rand.between(35, hollow.radius(angle) * 0.29) : hollow.radius(angle) * rand.between(0.5, 0.98);
            int x = at(angle, distance, true);
            int z = at(angle, distance, false);
            Hollow.Column column = hollow.column(x, z);
            if (!isFree(x, z) || column.terrace() == 1 || column.terrace() > 0 && column.fromEdge() < PROMENADE + 1.5 || column.toRise() < 2.5) {
                continue;
            }
            int room = lots.stream().anyMatch(lot -> !lot.hangs && lot.isWithin(x, z, 4)) || column.terrace() > 0 ? 0 : 4;
            Growth plant = Growth.sprout(x, z, column.terrace() == 0 ? hollow.garden(column, x, z) : Hollow.height(column.terrace()), room, rand);
            if (plants.stream().noneMatch(other -> Math.hypot(other.x() - x, other.z() - z) < (other.size() + plant.size()) * 0.8)) {
                plants.add(plant);
            }
        }
        lamps.removeIf(lamp -> ruin.damage(lamp[0], lamp[1]) >= 0.2);
        plants.removeIf(plant -> ruin.damage(plant.x(), plant.z()) >= 0.2);
    }

    private boolean isFree(int x, int z) {
        return hollow.besideStairway(x, z) > Hollow.STAIRWAY + 1.5 && lots.stream().noneMatch(lot -> !lot.hangs && lot.isWithin(x, z, 1))
                && bridges.stream().noneMatch(bridge -> Math.abs(bridge.hit(x, z).across()) < 3);
    }

    // ---- The sun, also for later

    public boolean isLit(int district) {
        return lantern.isLit(district);
    }

    public int districtAt(int x, int z) {
        return hollow.district(x, z);
    }

    /** True where a light would hang in the air if this district had its sun. */
    public boolean isRay(int x, int y, int z) {
        return isRay(x, y, z, lots);
    }

    private boolean isRay(int x, int y, int z, List<HiddenLot> near) {
        boolean even = (x & 7) == 0 && (y & 7) == 0 && (z & 7) == 0;
        boolean odd = (x & 7) == 4 && (y & 7) == 4 && (z & 7) == 4;
        if (!even && !odd || Math.hypot(Math.hypot(x - hollow.x, z - hollow.z), y - Lantern.Y) < Lantern.RADIUS + 2.5) {
            return false;
        }
        for (HiddenLot lot : near) {
            if (lot.contains(x, z) && y >= lot.bottom() && y < lot.top()) {
                return false;
            }
        }
        return true;
    }

    /** The district whose shutter covers this place, or -1. */
    public int shutter(int x, int y, int z) {
        return lantern.shutter(x, y, z);
    }

    /** Whether this block is part of a shutter, and not something a player put there. */
    public boolean isShutter(String block) {
        return block.equals(Lantern.SHUTTER) || block.equals(Lantern.PATTERN);
    }

    /** The number of the socket at this place, or -1. */
    public int socketAt(int x, int y, int z) {
        return lots.stream().mapToInt(lot -> lot.socketAt(x, y, z)).max().orElse(-1);
    }

    /** Where the socket with this number is: x, y and z, or null. */
    public int[] socket(int number) {
        return lots.stream().map(lot -> lot.socket(number)).filter(Objects::nonNull).findFirst().orElse(null);
    }

    /** True for places in the cavern itself, not in the rock around it. */
    public boolean contains(int x, int y, int z) {
        Hollow.Column column = hollow.column(x, z);
        return column.t() < 1 && y > Hollow.height(0) - 6 && y < hollow.roof(column, x, z);
    }

    // ---- Building

    void build(Canvas canvas) {
        List<HiddenLot> here = lots.stream().filter(lot -> lot.minX - 4 <= canvas.minX() + 15 && lot.minZ - 4 <= canvas.minZ() + 15
                && lot.minX + lot.design.size + 4 > canvas.minX() && lot.minZ + lot.design.size + 4 > canvas.minZ()).toList();
        for (int x = canvas.minX(); x < canvas.minX() + 16; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                Hollow.Column column = hollow.column(x, z);
                if (column.distance() > HiddenCity.REACH) {
                    continue;
                }
                HiddenLot lot = null;
                HiddenLot near = null;
                for (HiddenLot each : here) {
                    if (!each.hangs) {
                        lot = each.contains(x, z) ? each : lot;
                        near = each.isWithin(x, z, 3) ? each : near;
                    }
                }
                if (column.t() < 1 || lot != null) {
                    dig(canvas, x, z, column, lot, here);
                } else if (column.t() < 1 + (Hollow.SHELL + 1) / column.radius() || near != null) {
                    seal(canvas, x, z, column, near);
                }
                if (lantern.contains(x, z)) {
                    int roof = hollow.roof(column, x, z);
                    for (int y = Lantern.Y - Lantern.RADIUS - 8; y < roof + 3; y++) {
                        String block = lantern.blockAt(x, y, z, roof);
                        if (block != null) {
                            canvas.set(x, y, z, block);
                        }
                    }
                }
            }
        }
        for (Growth plant : plants) {
            if (Math.abs(plant.x() - canvas.minX() - 8) < 18 && Math.abs(plant.z() - canvas.minZ() - 8) < 18) {
                plant.build(canvas, lantern.isLit(hollow.district(plant.x(), plant.z())), mood);
            }
        }
        for (int[] lamp : lamps) {
            if (lamp[0] >> 4 == canvas.minX() >> 4 && lamp[1] >> 4 == canvas.minZ() >> 4) {
                lamp(canvas, lamp[0], lamp[2] + 1, lamp[1]);
            }
        }
        for (HiddenLot lot : here) {
            build(canvas, lot);
        }
        for (Bridge bridge : bridges) {
            build(canvas, bridge);
        }
        for (int[] well : wells) {
            sink(canvas, well[0], well[1]);
        }
    }

    /** Where the wells are, for tests. */
    List<int[]> wells() {
        return wells;
    }

    private void sink(Canvas canvas, int wellX, int wellZ) {
        for (int x = Math.max(canvas.minX(), wellX - 1); x <= Math.min(canvas.minX() + 15, wellX + 2); x++) {
            for (int z = Math.max(canvas.minZ(), wellZ - 1); z <= Math.min(canvas.minZ() + 15, wellZ + 2); z++) {
                boolean inside = x >= wellX && x <= wellX + 1 && z >= wellZ && z <= wellZ + 1;
                int top = canvas.surface(x, z);
                for (int y = hollow.roof(hollow.column(x, z), x, z) - 1; y < top + 3; y++) {
                    double roll = hollow.roll(x, y, z);
                    if (inside || y > top) {
                        canvas.set(x, y, z, Decay.AIR);
                    } else {
                        canvas.set(x, y, z, y == top ? roll < 0.5 ? "mossy_cobblestone" : "cobblestone" : y > 48 ? roll < 0.3 ? "mossy_stone_bricks" : "stone_bricks" : "tuff_bricks");
                    }
                }
            }
        }
    }

    private void dig(Canvas canvas, int x, int z, Hollow.Column column, HiddenLot lot, List<HiddenLot> here) {
        int steps = lot != null ? lot.ground * 2 + 2 : hollow.steps(column, x, z);
        boolean stairway = lot == null && steps > Hollow.height(column.terrace()) * 2 + 2;
        int ground = Math.floorDiv(steps, 2) - 1;
        boolean garden = lot == null && column.terrace() == 0 && !stairway && !isCauseway(x, z);
        if (garden) {
            ground = hollow.garden(column, x, z);
        }
        int roof = hollow.roof(column, x, z);
        if (lot != null) {
            roof = Math.min(Hollow.APEX + 2, Math.max(roof, lot.top() + 3));
        }
        roof = Math.max(ground + 5, roof);
        int rubble = lot == null ? ruin.rubble(x, z) : 0;
        roof += ruin.hole(x, z);
        boolean lit = lantern.isLit(hollow.district(x, z));
        for (int y = Math.min(ground - Hollow.SHELL, LOWEST); y < ground; y++) {
            if (!canvas.isSolid(x, y, z) || y >= ground - 2) {
                canvas.set(x, y, z, y < -40 ? "deepslate" : "tuff");
            }
        }
        canvas.set(x, ground, z, lot != null ? "tuff" : stairway || isCauseway(x, z) && column.terrace() == 0 ? "smooth_sandstone" : cover(x, z, column, lit));
        for (int y = ground + 1; y < roof; y++) {
            boolean ray = lit && y > ground + 1 && y < roof - 1 && isRay(x, y, z, here);
            canvas.set(x, y, z, garden && y <= Hollow.WATER ? "water" : ray ? LIGHT : Decay.AIR);
        }
        for (int y = roof; y < roof + Hollow.SHELL; y++) {
            if (!canvas.isSolid(x, y, z) || y < roof + 2) {
                canvas.set(x, y, z, ceiling(x, y, z));
            }
        }
        if (lot == null) {
            if (column.terrace() > 0 && !stairway) {
                cliff(canvas, x, z, column);
            }
            if (stairway && Math.floorMod(steps, 2) == 1) {
                canvas.set(x, ground + 1, z, "smooth_sandstone_slab");
            }
            detail(canvas, x, z, column, stairway, ground, steps, lit);
            for (int up = 1; up <= rubble; up++) {
                double roll = hollow.roll(x, ground + up, z);
                canvas.set(x, ground + up, z, up == rubble && roll < 0.3 ? "cobbled_deepslate_slab" : roll < 0.4 ? "cobbled_deepslate" : roll < 0.7 ? "tuff" : roll < 0.85 ? "cobblestone" : "stone");
            }
        }
        hang(canvas, x, z, column, ground + rubble, roof, lit);
    }

    /** Rock right behind the walls of the cavern, so that no water, lava or cave opens into it. */
    private void seal(Canvas canvas, int x, int z, Hollow.Column column, HiddenLot near) {
        int floor = Hollow.height(Hollow.TERRACES - 1);
        int roof = near != null ? Math.max(hollow.roof(column, x, z), near.top() + 3) : hollow.roof(column, x, z);
        boolean surface = (column.t() - 1) * column.radius() < 1.6;
        for (int y = floor - Hollow.SHELL; y < Math.min(roof + Hollow.SHELL, HiddenCity.ROOF); y++) {
            if (surface && y > floor && y <= roof + 1) {
                // Whatever cut this hollow out melted the rock instead of breaking it
                int up = y - floor;
                canvas.set(x, y, z, up == 1 || up == 9 ? "polished_tuff" : up % 4 == 2 ? "polished_deepslate" : "smooth_basalt");
            } else if (!canvas.isSolid(x, y, z)) {
                canvas.set(x, y, z, "tuff");
            }
        }
    }

    /** The two stairways that begin and end at the gate's axis go on across the lake. */
    private boolean isCauseway(int x, int z) {
        return Math.abs(-(x - hollow.x) * Math.sin(hollow.gate) + (z - hollow.z) * Math.cos(hollow.gate)) <= Hollow.STAIRWAY + 0.5;
    }

    /** What lies on top of the ground. */
    private String cover(int x, int z, Hollow.Column column, boolean lit) {
        double roll = hollow.roll(x, 0, z);
        double patch = hollow.patch(x, z);
        double damage = ruin.damage(x, z);
        if (damage > 0.35) {
            return roll < 0.5 ? "cobbled_deepslate" : roll < 0.75 ? "gravel" : "tuff";
        }
        if (column.terrace() == 0) {
            int ground = hollow.garden(column, x, z);
            return ground < Hollow.WATER ? patch > 0.6 ? "clay" : roll < 0.12 ? "gravel" : "sand" : ground == Hollow.WATER ? "sand"
                    : !lit ? patch > 0.5 ? "mycelium" : roll < 0.5 ? "podzol" : "coarse_dirt" : patch > 0.32 ? "moss_block" : roll < 0.5 ? "podzol" : "rooted_dirt";
        }
        if (column.fromEdge() < PROMENADE) {
            double off = column.fromEdge();
            boolean old = !mood.recent() && (mood.intact() ? 0 : 0.18) > roll;
            return off < 1 || off > PROMENADE - 1 ? "polished_tuff" : old ? lit ? "moss_block" : "gravel" : off >= 3 && off < 4 ? "polished_granite" : roll < 0.12 ? "sandstone" : "smooth_sandstone";
        }
        if (column.terrace() == 1) {
            return field(x, z, column) == 0 ? "water" : !lit && !mood.recent() ? "coarse_dirt" : "farmland[moisture=7]";
        }
        return patch > 0.6 ? "moss_block" : patch > 0.4 ? "packed_mud" : roll < 0.6 ? "smooth_sandstone" : "sandstone";
    }

    /** Fields are strips across the terrace with a ditch after every eighth row: 0 is the ditch, and other numbers say how far from it. */
    private int field(int x, int z, Hollow.Column column) {
        return Math.floorMod((int) Math.floor((column.angle() + Math.PI) * column.radius() * 0.4), 8);
    }

    private String ceiling(int x, int y, int z) {
        double roll = hollow.roll(x, y, z);
        double patch = hollow.patch(x + 200, z);
        // A few lights that nobody ever turned off, small and far apart
        return roll < 0.004 ? "pearlescent_froglight[axis=y]" : patch > 0.62 ? "moss_block" : patch < 0.33 ? "dripstone_block" : roll < 0.3 ? "tuff" : y < 0 ? "deepslate" : "stone";
    }

    /** The front of a terrace, with rows of doors and windows cut into it. */
    private void cliff(Canvas canvas, int x, int z, Hollow.Column column) {
        double from = column.fromEdge();
        if (from >= 3.2 || ruin.damage(x, z) > 0.5) {
            return;
        }
        int low = Hollow.height(column.terrace() - 1);
        int high = Hollow.height(column.terrace());
        double around = column.angle() * column.radius() * (column.terrace() + 1.5) / 5.5;
        double off = Math.abs(Math.IEEEremainder(around, 8));
        int number = (int) Math.floor(around / 8 + 0.5);
        double kind = hollow.roll(number, column.terrace(), 77);
        String face = STONES.get(hollow.district(x, z) % 3).equals("clay") ? "mud_bricks" : "tuff_bricks";
        for (int y = low + 1; y < high; y++) {
            int up = y - low;
            boolean arch = off < 1.6 && up <= 3 || off < 0.6 && up == 4;
            boolean window = up >= 6 && up <= 7 && up < high - low - 1 && off < 1.1;
            String block = up == high - low - 1 ? "chiseled_tuff_bricks" : off > 3.4 ? "polished_tuff" : face;
            if (arch && kind < 0.8) {
                block = from < 1.7 ? Decay.AIR : from < 2.7 && off < 0.6 && up == 3 ? lampBlock(x, y, z) : kind < 0.4 && up < 3 && off < 1.1 ? "stripped_mangrove_wood" : "polished_tuff";
            } else if (window && from < 1) {
                block = mood.recent() || hollow.roll(x, y, z) < 0.6 ? "orange_stained_glass" : Decay.AIR;
            } else if (window && from < 2.2) {
                block = lampBlock(number, y, column.terrace());
            }
            canvas.set(x, y, z, block);
        }
    }

    /** A lamp that shares the fate of its district. */
    private String lampBlock(int x, int y, int z) {
        return "waxed_copper_bulb[lit=" + (mood.recent() ? hollow.roll(x, y, z) < 0.6 : hollow.roll(x, y, z) < 0.12) + "]";
    }

    /** Parapets, crops and undergrowth. */
    private void detail(Canvas canvas, int x, int z, Hollow.Column column, boolean stairway, int ground, int steps, boolean lit) {
        double beside = hollow.besideStairway(x, z);
        double roll = hollow.roll(x, 7, z);
        if (ruin.damage(x, z) > 0.25) {
            return;
        }
        boolean causeway = column.terrace() == 0 && isCauseway(x, z);
        if (stairway || causeway) {
            double edge = causeway && !stairway ? Math.abs(-(x - hollow.x) * Math.sin(hollow.gate) + (z - hollow.z) * Math.cos(hollow.gate)) : beside;
            if (edge > Hollow.STAIRWAY - 0.5) {
                canvas.set(x, ground + 1, z, "polished_tuff");
                canvas.set(x, ground + 2, z, "tuff_brick_wall");
            }
            return;
        }
        if (column.terrace() == 0) {
            if (ground >= Hollow.WATER + 1) {
                undergrowth(canvas, x, ground + 1, z, lit, roll * 1.2);
            } else if (ground < Hollow.WATER && ground > Hollow.WATER - 3 && lit && roll < 0.05) {
                canvas.set(x, Hollow.WATER + 1, z, "lily_pad");
            }
            return;
        }
        if (column.fromEdge() < 1 && beside > Hollow.STAIRWAY + 0.5) {
            boolean bridge = column.terrace() == Hollow.TERRACES - 1 && bridges.stream().anyMatch(each -> Math.abs(each.hit(x, z).across()) < 1.7);
            if (!bridge) {
                canvas.set(x, ground + 1, z, "tuff_brick_wall");
            }
        } else if (column.fromEdge() >= PROMENADE) {
            if (column.terrace() == 1) {
                int row = field(x, z, column);
                boolean shines = lit || mood.intact() && mood.recent();
                if (row > 0 && shines) {
                    String crop = List.of("wheat[age=7]", "carrots[age=7]", "potatoes[age=7]", "beetroots[age=3]").get(Math.floorMod((int) ((column.angle() + 4) * 9), 4));
                    if (mood.recent() || roll < 0.3) {
                        canvas.set(x, ground + 1, z, crop);
                    }
                }
            } else if (hollow.patch(x, z) > 0.55) {
                undergrowth(canvas, x, ground + 1, z, lit, roll);
            }
        }
    }

    private void undergrowth(Canvas canvas, int x, int y, int z, boolean lit, double roll) {
        if (canvas.isSolid(x, y - 1, z)) {
            String plant = lit ? roll < 0.16 ? "moss_carpet" : roll < 0.3 ? "short_grass" : roll < 0.36 ? "fern" : roll < 0.39 ? "azalea" : roll < 0.405 ? "flowering_azalea" : roll < 0.42 ? "torchflower" : null
                    : roll < 0.06 ? "brown_mushroom" : roll < 0.09 ? "red_mushroom" : roll < 0.11 ? "dead_bush" : null;
            if (plant != null) {
                canvas.set(x, y, z, plant);
            }
        }
    }

    /** Whatever hangs from the roof here. */
    private void hang(Canvas canvas, int x, int z, Hollow.Column column, int ground, int roof, boolean lit) {
        double roll = hollow.roll(x, 40, z);
        double patch = hollow.patch(x + 200, z);
        int room = roof - ground - 5;
        if (column.distance() < 24 || room < 4) {
            return;
        }
        if (patch > 0.62 && roll < 0.08) {
            int length = Math.min(room, 1 + (int) (hollow.roll(x, 41, z) * 9));
            for (int i = 1; i <= length; i++) {
                boolean berries = hollow.roll(x, 50 + i, z) < 0.35;
                canvas.set(x, roof - i, z, (i == length ? "cave_vines[berries=" : "cave_vines_plant[berries=") + berries + "]");
            }
        } else if (patch > 0.6 && roll > 0.985) {
            canvas.set(x, roof - 1, z, "spore_blossom");
        } else if (patch < 0.33 && roll < 0.14) {
            int length = Math.min(room, 1 + (int) (hollow.roll(x, 41, z) * 4));
            for (int i = 1; i <= length; i++) {
                String part = i == length ? "tip" : i == length - 1 ? "frustum" : i == 1 ? "base" : "middle";
                canvas.set(x, roof - i, z, "pointed_dripstone[thickness=" + part + ",vertical_direction=down]");
            }
        }
    }

    // ---- Things on the ground and in the air

    private void lamp(Canvas canvas, int x, int y, int z) {
        boolean lit = lantern.isLit(hollow.district(x, z));
        double roll = hollow.roll(x, y, z);
        boolean burns = lit ? mood.recent() || roll < 0.7 : mood.recent() && roll < 0.25;
        canvas.set(x, y, z, "chiseled_tuff_bricks");
        for (int i = 1; i <= 3; i++) {
            canvas.set(x, y + i, z, "polished_tuff_wall[up=true]");
        }
        canvas.set(x, y + 4, z, "waxed_copper_bulb[lit=" + burns + "]");
        canvas.set(x, y + 5, z, "waxed_cut_copper_slab");
    }

    private void build(Canvas canvas, HiddenLot lot) {
        for (int x = Math.max(lot.minX, canvas.minX()); x < Math.min(lot.minX + lot.design.size, canvas.minX() + 16); x++) {
            for (int z = Math.max(lot.minZ, canvas.minZ()); z < Math.min(lot.minZ + lot.design.size, canvas.minZ() + 16); z++) {
                boolean lit = lantern.isLit(lot.district);
                for (int y = lot.bottom(); y < lot.top(); y++) {
                    String block = lot.blockAt(x, y, z, lit);
                    if (block == null) {
                        continue;
                    }
                    if (block.startsWith(Building.LOOT)) {
                        String name = Skin.nameOf(block);
                        canvas.container(x, y, z, "chest" + block.substring(name.length()), lot.isSecret(x, y, z) ? "hidden/crystal" : name.substring(Building.LOOT.length()));
                    } else if (block.startsWith(Design.LIFE)) {
                        String[] parts = Skin.nameOf(block).split(":");
                        servant(canvas, x, y, z, parts[1], parts[2]);
                    } else if (block.startsWith(Design.SOCKET)) {
                        socket(canvas, x, y, z, Integer.parseInt(block.substring(Design.SOCKET.length())));
                    } else {
                        canvas.set(x, y, z, block);
                    }
                }
                if (lot.hangs) {
                    // Whatever reaches the highest layer goes on into the rock
                    String mast = lot.blockAt(x, lot.top() - 1, z, lit);
                    int roof = hollow.roof(hollow.column(x, z), x, z) + ruin.hole(x, z);
                    for (int y = lot.top(); y <= roof + 1 && mast != null && Decay.isFloor(mast) && !mast.equals(Decay.AIR); y++) {
                        canvas.set(x, y, z, mast);
                    }
                } else {
                    int rubble = ruin.rubble(x, z) - 2;
                    for (int y = lot.ground + 1; y <= lot.ground + rubble; y++) {
                        canvas.set(x, y, z, hollow.roll(x, y, z) < 0.6 ? "cobbled_deepslate" : "tuff");
                    }
                }
            }
        }
    }

    /** Their servants were machines. While somebody had been here to wind them up, they still went about their work. */
    private void servant(Canvas canvas, int x, int y, int z, String kind, String job) {
        if (!kind.equals("copper_golem")) {
            if (mood.recent()) {
                canvas.life(x, y, z, kind, job);
            }
        } else if (mood.recent()) {
            canvas.life(x, y, z, kind, job);
        } else {
            double roll = hollow.roll(x, y, z);
            canvas.set(x, y, z, "oxidized_copper_golem_statue[copper_golem_pose=" + List.of("standing", "sitting", "running", "star").get((int) (roll * 3.2)) + ",facing="
                    + List.of("north", "east", "south", "west").get((int) (roll * 100) % 4) + "]");
        }
    }

    /** Sockets 0 to 5 hold the crystals of the districts. The seventh is one that somebody covered up. */
    private void socket(Canvas canvas, int x, int y, int z, int number) {
        canvas.set(x, y, z, "abandonedcities:crystal_socket[filled=" + (number < Hollow.DISTRICTS && lantern.isLit(number)) + "]");
        if (number >= Hollow.DISTRICTS) {
            canvas.set(x, y + 1, z, "waxed_oxidized_cut_copper");
        }
    }

    private boolean isUnderHanging(int x, int z) {
        return lots.stream().anyMatch(lot -> lot.hangs && lot.contains(x, z));
    }

    private void build(Canvas canvas, Bridge bridge) {
        int deck = Hollow.height(Hollow.TERRACES - 1);
        if (Math.max(bridge.x1, bridge.x2) + 3 < canvas.minX() || Math.min(bridge.x1, bridge.x2) - 3 > canvas.minX() + 15
                || Math.max(bridge.z1, bridge.z2) + 3 < canvas.minZ() || Math.min(bridge.z1, bridge.z2) - 3 > canvas.minZ() + 15) {
            return;
        }
        for (int x = canvas.minX(); x < canvas.minX() + 16; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                Lines.Hit<Bridge> hit = bridge.hit(x, z);
                double across = Math.abs(hit.across());
                Hollow.Column column = hollow.column(x, z);
                if (across > 2.3 || column.terrace() == Hollow.TERRACES - 1 || isUnderHanging(x, z)
                        || ruin.damage(x, z) > 0.3 + hollow.roll(x, 3, z) * 0.2) {
                    continue;
                }
                int along = (int) Math.floor(hit.along());
                if (across > 1.5) {
                    canvas.set(x, deck, z, "waxed_cut_copper");
                    canvas.set(x, deck + 1, z, "waxed_copper_bars");
                    if (along % 9 == 4 && Math.abs(across - 1.9) < 0.5) {
                        int roof = hollow.roof(column, x, z);
                        for (int y = deck + 2; y < roof; y++) {
                            canvas.set(x, y, z, "iron_chain[axis=y]");
                        }
                    }
                } else {
                    canvas.set(x, deck, z, across < 0.6 ? "waxed_copper_grate" : "polished_tuff");
                    for (int y = deck + 1; y < deck + 4; y++) {
                        canvas.set(x, y, z, Decay.AIR);
                    }
                }
            }
        }
    }
}
