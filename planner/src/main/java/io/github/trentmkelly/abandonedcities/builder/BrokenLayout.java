package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.builder.IslandMap.Isle;
import io.github.trentmkelly.abandonedcities.builder.Lanes.Use;
import io.github.trentmkelly.abandonedcities.planner.BrokenCity;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;

/** The plan of a city in the End: its bridges, streets and houses, and which places came apart. */
final class BrokenLayout {

    /** What the city is made of, the same for all of them. */
    record Stock(Map<String, Palette> palettes, Map<String, List<String>> worn, Map<String, List<Design>> designs) {
    }

    /** A place that came apart, most of all in its middle. */
    record Zone(double x, double y, double z, double radius) {
    }

    /** A round place, with rings in its pavement. */
    record Square(int x, int z, double radius, int age) {
    }

    /** Something small beside the streets. {@code ground} is the layer it stands on. */
    record Prop(Kind kind, int x, int z, int ground, int age, int turns) {
        enum Kind { LAMP, BENCH, CHORUS }
    }

    /** The round piece of the sea bed that they came with. {@code y} is its middle, which is also its surface. */
    record Landing(int x, int y, int z) {
        static final int RADIUS = 13;
    }

    static final int PARTS = 3;
    /** Nothing this close to the middle of the heart ever broke. */
    static final int CORE = 9;
    private static final double STREET = 2.4;
    private static final double LANE = 1.7;
    private static final double PATH = 1;
    /** Least area of an island for each great house on it. */
    private static final int GREAT_AREA = 7000;
    private static final int MOST_DOCKS = 3;
    private static final int MOST_RIMS = 9;
    private static final int MOST_HANGING = 5;
    private static final int LAMPS = 15;
    /** Distance from the middle at which houses of another age begin. */
    private static final int NEW_QUARTER = 85;
    /** Half the width of the shaft from a street down to a house that hangs below it. */
    static final int SHAFT = 3;
    /** Drawn for the stones of the last age, wherever they stand. */
    private static final Set<String> LATE = Set.of("the_meadow", "ship_cradle", "cells");
    private static final int[][] SIDES = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    final BrokenCity city;
    final IslandMap land;
    final Crossings map;
    final Lanes lanes;
    final List<Span> spans = new ArrayList<>();
    final List<BrokenLot> lots = new ArrayList<>();
    final List<Tether> tethers = new ArrayList<>();
    final List<Square> squares = new ArrayList<>();
    final List<Zone> zones = new ArrayList<>();
    final List<Prop> props = new ArrayList<>();
    /** The middle of the city, where the needle is. */
    final int x;
    final int z;
    BrokenLot heart;
    Landing landing;
    /** Distance to the ways that must never break, up to {@link #SPARED}. */
    private final float[] spared;
    private static final int SPARED = 9;
    private final Stock stock;
    private final double turn;
    private final Map<String, List<Design>> waiting = new HashMap<>();

    BrokenLayout(BrokenCity city, IslandMap land, Stock stock) {
        this.city = city;
        this.land = land;
        this.stock = stock;
        this.map = new Crossings(city, land, Rand.at(city.luck(), "crossings", 0, 0));
        this.lanes = new Lanes(land);
        this.x = map.main.x();
        this.z = map.main.z();
        Rand rand = Rand.at(city.luck(), "layout", 0, 0);
        this.turn = rand.between(0, Math.PI * 2);
        this.spared = new float[land.size * land.size];
        Arrays.fill(spared, SPARED);
        squares(rand);
        bridges(rand);
        greats(rand);
        docks(rand);
        hanging(rand);
        rims(rand);
        branches();
        homes(rand);
        tethers(rand);
        int[] back = ways();
        zones(rand, back);
        crystals(rand, back);
        furnish(rand);
    }

    /** Which of the three parts of the city a place belongs to. */
    int partAt(double px, double pz) {
        return (int) Math.floor(Math.floorMod((long) Math.floor(Math.toDegrees(Math.atan2(pz - z, px - x) + turn)), 360) / 120.0);
    }

    /** From 0 where something never breaks to 1 where nothing holds it. */
    double freedom(int px, int pz) {
        double core = Math.clamp((Math.hypot(px - x, pz - z) - CORE - 0.5) / 5, 0, 1);
        double way = land.contains(px, pz) ? Math.clamp((spared[land.index(px, pz)] - 3) / 6.0, 0, 1) : 1;
        return Math.min(core, way);
    }

    /** How hard the city was torn here, from 0 to 1. */
    double strain(double px, double py, double pz) {
        double most = 0;
        for (Zone zone : zones) {
            most = Math.max(most, 1 - Math.sqrt(square(px - zone.x) + square((py - zone.y) * 0.8) + square(pz - zone.z)) / zone.radius);
        }
        return most <= 0 ? 0 : most * freedom((int) Math.floor(px), (int) Math.floor(pz));
    }

    private static double square(double v) {
        return v * v;
    }

    /** The age of the houses around here. The largest island took longer to fill than any other, away from where they came from. */
    int ageAt(int px, int pz) {
        int isle = land.isle(px, pz);
        if (isle == map.main.number() && map.arrival != null) {
            double dx = x - map.arrival.x();
            double dz = z - map.arrival.z();
            double beyond = ((px - x) * dx + (pz - z) * dz) / Math.hypot(dx, dz) + 14 * Math.sin((px - pz) / 23.0);
            return beyond < -NEW_QUARTER ? 1 : beyond > NEW_QUARTER ? 3 : 2;
        }
        return isle < 0 || map.ages[isle] == 0 ? 2 : map.ages[isle];
    }

    private Skin skin(int age, int px, int pz) {
        int isle = land.isle(px, pz);
        String stone = age == 1 ? "pale" : age == 3 ? "dark" : Rand.roll(city.luck(), isle, 6, 0) < 0.6 == Rand.roll(city.luck(), px, 6, pz) < 0.75 ? "violet" : "straw";
        Palette palette = stock.palettes.get(stone);
        return new Skin(palette, Skin.walls(palette, Math.floorMod(px * 31 + pz, 1 << 20)));
    }

    /** What streets are made of, the same all over an island. */
    Skin streetSkin(int age, int isle) {
        Palette palette = stock.palettes.get(age == 1 ? "pale" : age == 3 ? "dark" : Rand.roll(city.luck(), isle, 6, 0) < 0.6 ? "violet" : "straw");
        return new Skin(palette, Skin.walls(palette, isle));
    }

    // ---- Choosing and placing designs

    /** Goes through all designs of a kind before any of them comes again. Null if there are none. */
    private Design next(String type, Rand rand) {
        List<Design> all = stock.designs.getOrDefault(type, List.of());
        List<Design> left = waiting.computeIfAbsent(type, key -> new ArrayList<>());
        if (left.isEmpty()) {
            left.addAll(all);
            Collections.shuffle(left, new Random(rand.nextLong()));
        }
        return left.isEmpty() ? null : left.removeLast();
    }

    private void giveBack(Design design) {
        waiting.get(design.type).add(design);
    }

    /** Designs are drawn with their front to the south, and turn clockwise. */
    private static int turnsTowards(double dx, double dz) {
        return Math.abs(dz) >= Math.abs(dx) ? dz > 0 ? 0 : 2 : dx > 0 ? 3 : 1;
    }

    /**
     * Where the northwest corner of a plot has to be, so that a certain column of it comes to lie here.
     *
     * @param along  columns from the left, looking at the back from the front
     * @param row    rows from the back
     */
    private static int[] corner(int size, int turns, int px, int pz, int along, int row) {
        int last = size - 1;
        return switch (turns) {
            case 0 -> new int[]{px - along, pz - row};
            case 1 -> new int[]{px - last + row, pz - along};
            case 2 -> new int[]{px - last + along, pz - last + row};
            default -> new int[]{px - row, pz - last + along};
        };
    }

    private BrokenLot lot(Design design, int minX, int minZ, int turns, int ground, int age) {
        int middleX = minX + design.size / 2;
        int middleZ = minZ + design.size / 2;
        int[] door = BrokenLot.doorstep(design, minX, minZ, turns);
        return new BrokenLot(design, skin(LATE.contains(design.id) ? 3 : age, middleX, middleZ), minX, minZ, turns, ground, land.isle(door[0], door[1]), partAt(middleX, middleZ), city.luck(), stock.worn);
    }

    private boolean isFree(int minX, int minZ, int size, int gap) {
        for (int px = minX - gap; px < minX + size + gap; px++) {
            for (int pz = minZ - gap; pz < minZ + size + gap; pz++) {
                Use here = lanes.at(px, pz);
                boolean around = px < minX || pz < minZ || px >= minX + size || pz >= minZ + size;
                if (here != Use.FREE && !(around && here != Use.LOT && here != Use.CROSSING) || Math.hypot(px - city.x(), pz - city.z()) > Crossings.EDGE + 10) {
                    return false;
                }
            }
        }
        return true;
    }

    /** Share of a plot's rows that have land under them, from the first of these to just before the last. */
    private double land(int minX, int minZ, int size, int turns, int from, int to) {
        int count = 0;
        for (int along = 0; along < size; along++) {
            for (int row = from; row < to; row++) {
                int px = minX + (turns == 0 ? along : turns == 1 ? size - 1 - row : turns == 2 ? size - 1 - along : row);
                int pz = minZ + (turns == 0 ? row : turns == 1 ? along : turns == 2 ? size - 1 - row : size - 1 - along);
                count += land.isLand(px, pz) ? 1 : 0;
            }
        }
        return count / (double) (size * (to - from));
    }

    private void claim(int minX, int minZ, int size, Use use, int feet) {
        for (int px = minX; px < minX + size; px++) {
            for (int pz = minZ; pz < minZ + size; pz++) {
                lanes.mark(px, pz, use, feet);
            }
        }
    }

    /** Builds here and leads a street to the door, or leaves everything as it was. */
    private boolean add(BrokenLot lot, double half, double longest) {
        claim(lot.minX, lot.minZ, lot.design.size, Use.LOT, 0);
        int[] door = lot.doorstep();
        if (lanes.isWalkable(door[0], door[1]) || lanes.join(door[0], door[1], lot.ground * 2 + 2, half, longest)) {
            lots.add(lot);
            return true;
        }
        claim(lot.minX, lot.minZ, lot.design.size, Use.FREE, 0);
        return false;
    }

    // ---- Squares

    private void squares(Rand rand) {
        int high = (int) Math.round(land.smooth(x, z, 14));
        disc(x, z, 34, 29, high * 2);
        squares.add(new Square(x, z, 34, 2));
        Design design = next("heart", rand);
        if (design != null) {
            int half = design.size / 2;
            heart = lot(design, x - half, z - half, rand.nextInt(4), high - 1, 2);
            claim(heart.minX, heart.minZ, design.size, Use.LOT, 0);
            lots.add(heart);
        }
        for (Isle isle : map.isles) {
            int age = map.ages[isle.number()];
            int feet = 2 * (int) Math.round(land.smooth(isle.x(), isle.z(), 6));
            if (isle == map.main) {
                continue;
            }
            if (isle == map.arrival) {
                disc(isle.x(), isle.z(), Landing.RADIUS + 5, Landing.RADIUS + 2, feet);
                landing = new Landing(isle.x(), feet / 2 - 1, isle.z());
                for (int dx = -Landing.RADIUS; dx <= Landing.RADIUS; dx++) {
                    for (int dz = -Landing.RADIUS; dz <= Landing.RADIUS; dz++) {
                        if (Math.hypot(dx, dz) <= Landing.RADIUS + 0.3) {
                            lanes.mark(isle.x() + dx, isle.z() + dz, Use.LOT, feet);
                        }
                    }
                }
                squares.add(new Square(isle.x(), isle.z(), Landing.RADIUS + 5, 1));
            } else if (map.isSmall(isle)) {
                small(isle, age, rand);
            } else {
                Design monument = isle.room() < 12 ? null : next("plaza", rand);
                double radius = monument == null ? 5 : monument.size / 2.0 + 5;
                disc(isle.x(), isle.z(), radius, 0, feet);
                squares.add(new Square(isle.x(), isle.z(), radius, age));
                if (monument != null) {
                    BrokenLot lot = lot(monument, isle.x() - monument.size / 2, isle.z() - monument.size / 2, rand.nextInt(4), feet / 2 - 1, age);
                    claim(lot.minX, lot.minZ, monument.size, Use.LOT, 0);
                    lots.add(lot);
                }
            }
        }
    }

    /** Paves a round place. Beyond {@code sure} only where there is land. */
    private void disc(int px, int pz, double radius, double sure, int feet) {
        int reach = (int) Math.ceil(radius);
        for (int dx = -reach; dx <= reach; dx++) {
            for (int dz = -reach; dz <= reach; dz++) {
                double distance = Math.hypot(dx, dz);
                if (distance <= radius + 0.3 && (distance <= sure || land.isLand(px + dx, pz + dz))) {
                    lanes.mark(px + dx, pz + dz, Use.SQUARE, feet);
                }
            }
        }
    }

    /** One small thing on an island of its own, with its front to the bridge. */
    private void small(Isle isle, int age, Rand rand) {
        Crossings.Gap gap = map.gaps.stream().filter(each -> each.a() == isle.number() || each.b() == isle.number()).findFirst().orElseThrow();
        boolean here = gap.a() == isle.number();
        double headX = here ? gap.x1() : gap.x2();
        double headZ = here ? gap.z1() : gap.z2();
        // Level with the end of the bridge, and as far behind it as there is land
        int level = here ? gap.from() : gap.to();
        Design design = next("islet", rand);
        int turns = turnsTowards(headX - isle.x(), headZ - isle.z());
        double length = Math.hypot(headX - isle.x(), headZ - isle.z());
        for (int back = 0; back <= 8 && design != null; back += 2) {
            int half = design.size / 2;
            int px = isle.x() - (int) Math.round((headX - isle.x()) / length * back);
            int pz = isle.z() - (int) Math.round((headZ - isle.z()) / length * back);
            BrokenLot lot = lot(design, px - half, pz - half, turns, level / 2 - 1, age);
            int[] door = lot.doorstep();
            if (Math.hypot(headX - door[0], headZ - door[1]) > Span.GRIP + 2.5 && land(lot.minX, lot.minZ, design.size, 0, 0, design.size) > 0.55) {
                disc(door[0], door[1], 1.5, 1.5, level);
                claim(lot.minX, lot.minZ, design.size, Use.LOT, 0);
                lots.add(lot);
                return;
            }
        }
        if (design != null) {
            giveBack(design);
        }
        disc(isle.x(), isle.z(), 2.5, 2.5, level);
    }

    // ---- Bridges

    private void bridges(Rand rand) {
        Map<Span.Kind, Integer> used = new HashMap<>();
        List<Crossings.Gap> left = new ArrayList<>(map.gaps);
        // Beyond bridges of light there must be something worth the way, but nothing that is needed to get them back
        List<Crossings.Gap> dead = new ArrayList<>(left.stream().filter(gap -> gap.length() >= Span.Kind.LIGHT.shortest && isDeadEnd(gap)).toList());
        dead.sort(Comparator.comparingDouble(gap -> -gap.length()));
        Set<Crossings.Gap> light = Set.copyOf(dead.subList(0, Math.min(dead.size(), map.gaps.size() > 7 ? 2 : 1)));
        for (Crossings.Gap gap : left) {
            Span.Kind kind = light.contains(gap) ? Span.Kind.LIGHT : null;
            boolean small = map.isSmall(land.isles.get(gap.a())) && land.isles.get(gap.a()) != map.main || map.isSmall(land.isles.get(gap.b())) && land.isles.get(gap.b()) != map.main;
            if (kind == null) {
                double best = 99;
                for (Span.Kind each : Span.Kind.values()) {
                    boolean fits = each != Span.Kind.LIGHT && gap.length() >= each.shortest && gap.length() <= each.longest;
                    if (!fits || small && (each == Span.Kind.HOUSES || each == Span.Kind.PENDANT || each == Span.Kind.GALLERY)) {
                        continue;
                    }
                    double score = used.getOrDefault(each, 0) + rand.nextDouble() * 0.9 - (each == Span.Kind.HOUSES ? 0.5 : 0);
                    if (score < best) {
                        best = score;
                        kind = each;
                    }
                }
            }
            used.merge(kind, 1, Integer::sum);
            int a = map.ages[gap.a()];
            int b = map.ages[gap.b()];
            // Whoever came later built the way
            int age = Math.max(a, b);
            double middleX = (gap.x1() + gap.x2()) / 2;
            double middleZ = (gap.z1() + gap.z2()) / 2;
            spans.add(new Span(kind, gap.x1(), gap.z1(), gap.x2(), gap.z2(), gap.from(), gap.to(), gap.a(), gap.b(), partAt(middleX, middleZ), age,
                    streetSkin(age, a >= b ? gap.a() : gap.b()), Rand.at(city.luck(), "span", (int) middleX, (int) middleZ).nextLong()));
        }
        for (Span span : spans) {
            cross(span);
        }
        for (Span span : spans) {
            double in = Span.GRIP + 1.5;
            lanes.join((int) Math.floor(span.x(-in)), (int) Math.floor(span.z(-in)), span.from, STREET, 400);
            lanes.join((int) Math.floor(span.x(span.length + in)), (int) Math.floor(span.z(span.length + in)), span.to, STREET, 400);
        }
    }

    private boolean isDeadEnd(Crossings.Gap gap) {
        for (int end : new int[]{gap.a(), gap.b()}) {
            Isle isle = land.isles.get(end);
            if (map.bridgesTo(isle) == 1 && isle != map.main && isle != map.arrival) {
                return true;
            }
        }
        return false;
    }

    private void cross(Span span) {
        double wide = span.reach() + 1.5;
        int reach = (int) (span.length / 2 + wide + Span.GRIP + 2);
        int middleX = (int) span.x(span.length / 2);
        int middleZ = (int) span.z(span.length / 2);
        for (int px = middleX - reach; px <= middleX + reach; px++) {
            for (int pz = middleZ - reach; pz <= middleZ + reach; pz++) {
                double u = span.u(px, pz);
                double v = span.v(px, pz);
                if (Math.abs(v) <= wide && u >= -Span.GRIP - 1 && u <= span.length + Span.GRIP + 1 && lanes.at(px, pz) != Use.LOT) {
                    boolean way = span.isWay(u, v) && span.kind != Span.Kind.LIGHT;
                    boolean square = lanes.at(px, pz) == Use.SQUARE;
                    if (way || !square) {
                        lanes.mark(px, pz, way ? Use.CROSSING : Use.BRIDGE, span.way(u));
                    }
                }
            }
        }
    }

    // ---- Large houses

    private void greats(Rand rand) {
        List<Isle> isles = new ArrayList<>(map.isles.stream().filter(isle -> !map.isSmall(isle)).toList());
        isles.sort(Comparator.comparingInt(isle -> -isle.area()));
        List<int[]> placed = new ArrayList<>();
        int least = Math.max(3, stock.designs.getOrDefault("great", List.of()).size());
        for (int round = 0; round < 4; round++) {
            for (Isle isle : isles) {
                if (placed.size() >= least + 4 || round * GREAT_AREA >= isle.area() && round > 0) {
                    continue;
                }
                Design design = next("great", rand);
                if (design == null) {
                    return;
                }
                BrokenLot lot = plateau(design, isle, placed);
                if (lot != null && add(lot, STREET, 200)) {
                    placed.add(new int[]{lot.middleX(), lot.middleZ()});
                } else {
                    giveBack(design);
                    Collections.shuffle(waiting.get("great"), new Random(rand.nextLong()));
                }
            }
        }
    }

    /** A flat place on this island, away from other great houses. Null if there is none. */
    private BrokenLot plateau(Design design, Isle isle, List<int[]> placed) {
        int size = design.size;
        BrokenLot best = null;
        double most = -99;
        for (int px = land.minX + 12; px < land.minX + land.size - 12; px += 3) {
            for (int pz = land.minZ + 12; pz < land.minZ + land.size - 12; pz += 3) {
                if (land.isle(px, pz) != isle.number() || land.inland(px, pz) < size * 0.42) {
                    continue;
                }
                double near = 99;
                for (int[] other : placed) {
                    near = Math.min(near, Math.hypot(other[0] - px, other[1] - pz));
                }
                double score = Rand.roll(city.luck(), px, 21, pz) * 3 - Math.abs(land.inland(px, pz) - size * 0.7) * 0.05;
                if (near < 48 || score <= most) {
                    continue;
                }
                int minX = px - size / 2;
                int minZ = pz - size / 2;
                int high = (int) Math.round(land.smooth(px, pz, size / 2));
                if (!isFree(minX, minZ, size, 3) || land(minX, minZ, size, 0, 0, size) < 0.94) {
                    continue;
                }
                int[] street = closest(px, pz);
                int turns = street == null ? 0 : turnsTowards(street[0] - px, street[1] - pz);
                most = score;
                best = lot(design, minX, minZ, turns, high - 1, 2);
            }
        }
        return best;
    }

    /** The closest place where people walk, looking only every few blocks. */
    private int[] closest(int px, int pz) {
        for (int reach = 4; reach < 160; reach += 4) {
            for (int step = -reach; step <= reach; step += 4) {
                for (int[] at : new int[][]{{px + step, pz - reach}, {px + step, pz + reach}, {px - reach, pz + step}, {px + reach, pz + step}}) {
                    if (lanes.isWalkable(at[0], at[1])) {
                        return at;
                    }
                }
            }
        }
        return null;
    }

    private void docks(Rand rand) {
        brinks("dock", MOST_DOCKS, 110, 5, STREET, rand);
    }

    private void rims(Rand rand) {
        brinks("rim", MOST_RIMS, 44, 0, LANE, rand);
    }

    /**
     * Houses on the edges of islands.
     *
     * @param front  rows from the front that need land, or 0 for half of them
     */
    private void brinks(String type, int most, int apart, int front, double half, Rand rand) {
        List<int[]> places = new ArrayList<>();
        for (int px = land.minX + 20; px < land.minX + land.size - 20; px += 2) {
            for (int pz = land.minZ + 20; pz < land.minZ + land.size - 20; pz += 2) {
                double inland = land.inland(px, pz);
                if (inland > 0 && inland <= 1.4 && isLarge(land.isle(px, pz))) {
                    places.add(new int[]{px, pz});
                }
            }
        }
        Collections.shuffle(places, new Random(rand.nextLong()));
        List<int[]> placed = new ArrayList<>();
        Design design = next(type, rand);
        for (int[] at : places) {
            if (design == null || placed.size() >= most) {
                break;
            }
            if (placed.stream().anyMatch(other -> Math.hypot(other[0] - at[0], other[1] - at[1]) < apart)) {
                continue;
            }
            int size = design.size;
            int rows = front == 0 ? size - size / 2 : front;
            for (int turns = 0; turns < 4; turns++) {
                int[] corner = corner(size, turns, at[0], at[1], size / 2, size - rows);
                int[] door = BrokenLot.doorstep(design, corner[0], corner[1], turns);
                if (land.inland(door[0], door[1]) < 2 || !isFree(corner[0], corner[1], size, 2) || land(corner[0], corner[1], size, turns, size - rows, size) < 0.8
                        || land(corner[0], corner[1], size, turns, 0, size - rows - 1) > (front == 0 ? 0.16 : 0.05)) {
                    continue;
                }
                int high = (int) Math.round(land.smooth(door[0], door[1], 3));
                BrokenLot lot = lot(design, corner[0], corner[1], turns, high - 1, ageAt(door[0], door[1]));
                if (Math.abs(land.top(at[0], at[1]) - high) <= 5 && isAbove(lot) && add(lot, half, 120)) {
                    placed.add(at);
                    design = next(type, rand);
                    break;
                }
            }
        }
        if (design != null) {
            giveBack(design);
        }
    }

    /** Whether the parts of a house that hang over the edge stay clear of the rock below. */
    private boolean isAbove(BrokenLot lot) {
        return lot.bottom() > 4 && Math.abs(lot.middleX() - city.x()) < Crossings.EDGE - 10 && Math.abs(lot.middleZ() - city.z()) < Crossings.EDGE - 10;
    }

    private boolean isLarge(int isle) {
        return isle >= 0 && map.ages[isle] > 0 && (isle == map.main.number() || !map.isSmall(land.isles.get(isle)));
    }

    /** Houses below the islands, like chandeliers. Only their stairs reach the street. */
    private void hanging(Rand rand) {
        List<int[]> places = new ArrayList<>();
        for (int px = land.minX + 20; px < land.minX + land.size - 20; px += 3) {
            for (int pz = land.minZ + 20; pz < land.minZ + land.size - 20; pz += 3) {
                double inland = land.inland(px, pz);
                if (inland >= 5 && inland <= 16 && isLarge(land.isle(px, pz))) {
                    places.add(new int[]{px, pz});
                }
            }
        }
        Collections.shuffle(places, new Random(rand.nextLong()));
        List<int[]> placed = new ArrayList<>();
        Design design = next("hanging", rand);
        for (int[] at : places) {
            if (design == null || placed.size() >= MOST_HANGING) {
                break;
            }
            if (placed.stream().anyMatch(other -> Math.hypot(other[0] - at[0], other[1] - at[1]) < 70)) {
                continue;
            }
            int wide = SHAFT * 2 + 1;
            int roof = 0;
            for (int px = at[0] - SHAFT; px <= at[0] + SHAFT; px++) {
                for (int pz = at[1] - SHAFT; pz <= at[1] + SHAFT; pz++) {
                    roof = land.isLand(px, pz) ? Math.max(roof, land.under(px, pz)) : 999;
                }
            }
            int high = (int) Math.round(land.smooth(at[0], at[1], SHAFT));
            int ground = roof + 2 - design.top;
            if (high - roof < 6 || ground + design.bottom < 3 || !isFree(at[0] - SHAFT, at[1] - SHAFT, wide, 2) || !isAiry(design, at, ground)) {
                continue;
            }
            int turns = rand.nextInt(4);
            int half = design.size / 2;
            BrokenLot lot = lot(design, at[0] - half, at[1] - half, turns, ground, ageAt(at[0], at[1]));
            claim(at[0] - SHAFT, at[1] - SHAFT, wide, Use.LOT, high * 2);
            int[] street = closest(at[0], at[1]);
            int side = street == null ? 0 : turnsTowards(street[0] - at[0], street[1] - at[1]);
            int[] door = BrokenLot.doorstep(SHAFT, wide, at[0] - SHAFT, at[1] - SHAFT, side);
            if (lanes.join(door[0], door[1], high * 2, LANE, 90)) {
                lot.street = high;
                lots.add(lot);
                placed.add(at);
                design = next("hanging", rand);
            } else {
                claim(at[0] - SHAFT, at[1] - SHAFT, wide, Use.FREE, 0);
            }
        }
        if (design != null) {
            giveBack(design);
        }
    }

    /** Whether most of a hanging house would be in the open, and nothing else hangs there. */
    private boolean isAiry(Design design, int[] at, int ground) {
        int half = design.size / 2;
        int stuck = 0;
        for (int dx = -half; dx <= half; dx++) {
            for (int dz = -half; dz <= half; dz++) {
                Use here = lanes.at(at[0] + dx, at[1] + dz);
                if (here == Use.BRIDGE || here == Use.CROSSING) {
                    return false;
                }
                int under = land.isLand(at[0] + dx, at[1] + dz) ? land.under(at[0] + dx, at[1] + dz) : 999;
                stuck += under < ground + design.top - 7 ? 1 : 0;
            }
        }
        for (BrokenLot other : lots) {
            boolean deep = other.hangs() || other.design.type.equals("rim") || other.design.type.equals("dock");
            if (deep && other.isWithin(at[0], at[1], half + 3)) {
                return false;
            }
        }
        return stuck < design.size * design.size / 12;
    }

    // ---- Streets and homes

    /** More streets, until no large piece of land is left that none of them reaches. */
    private void branches() {
        for (int tries = 0; tries < 90; tries++) {
            int[] best = null;
            double most = 26;
            for (int px = land.minX + 12; px < land.minX + land.size - 12; px += 6) {
                for (int pz = land.minZ + 12; pz < land.minZ + land.size - 12; pz += 6) {
                    int isle = land.isle(px, pz);
                    if (!isLarge(isle) || land.inland(px, pz) < 6 || lanes.at(px, pz) != Use.FREE || Math.hypot(px - city.x(), pz - city.z()) > Crossings.EDGE - 22) {
                        continue;
                    }
                    double far = distance(px, pz, most) + Rand.roll(city.luck(), px, 14, pz) * 4;
                    if (far > most) {
                        most = far;
                        best = new int[]{px, pz};
                    }
                }
            }
            if (best == null) {
                return;
            }
            int feet = 2 * (int) Math.round(land.smooth(best[0], best[1], 3));
            if (!lanes.join(best[0], best[1], feet, LANE, 260)) {
                // Cut off by something. Marked, so that it is not tried again
                lanes.mark(best[0], best[1], Use.KERB, feet);
            }
        }
    }

    /** Distance to the closest street, up to 60, or just some smaller number if it is less than {@code least}. */
    private double distance(int px, int pz, double least) {
        double best = 60;
        for (int dx = -60; dx <= 60; dx += 3) {
            for (int dz = -60; dz <= 60; dz += 3) {
                double far = Math.hypot(dx, dz);
                if (far < best && lanes.isWalkable(px + dx, pz + dz) && land.isle(px + dx, pz + dz) == land.isle(px, pz)) {
                    best = far;
                    if (best < least - 4) {
                        return best;
                    }
                }
            }
        }
        return best;
    }

    private void homes(Rand rand) {
        for (Lanes.Lane lane : List.copyOf(lanes.lanes)) {
            if (lane.half() < LANE) {
                continue;
            }
            double[] wait = {0, 0};
            double[] last = lane.points().getFirst();
            for (double[] point : lane.points()) {
                double length = Math.hypot(point[0] - last[0], point[1] - last[1]);
                if (length < 1.2) {
                    continue;
                }
                double dx = (point[0] - last[0]) / length;
                double dz = (point[1] - last[1]) / length;
                last = point;
                for (int side = 0; side < 2; side++) {
                    wait[side] -= length;
                    if (wait[side] <= 0) {
                        double out = side == 0 ? 1 : -1;
                        BrokenLot built = home(point, -dz * out, dx * out, lane.half(), rand);
                        if (built != null) {
                            wait[side] = built.design.size * 0.6 + rand.nextInt(5);
                        }
                    }
                }
            }
        }
    }

    /** A home beside this point of a street, in the direction of dx and dz from it, or null. */
    private BrokenLot home(double[] point, double dx, double dz, double half, Rand rand) {
        int px = (int) Math.floor(point[0]);
        int pz = (int) Math.floor(point[1]);
        if (land.isle(px, pz) < 0) {
            return null;
        }
        int age = ageAt(px, pz);
        // Some of the oldest and the newest are found where they would not be expected
        double roll = rand.nextDouble();
        age = roll < 0.1 && age < 3 ? age + 1 : roll > 0.93 && age > 1 ? age - 1 : age;
        String type = age == 1 ? "home_first" : age == 2 ? "home_second" : "home_third";
        Design design = next(type, rand);
        if (design == null) {
            return null;
        }
        int turns = turnsTowards(-dx, -dz);
        int feet = lanes.feet(px, pz);
        for (double away = half + 1.4; away <= half + 6; away += 1) {
            int doorX = (int) Math.floor(point[0] + dx * away);
            int doorZ = (int) Math.floor(point[1] + dz * away);
            int[] corner = corner(design.size, turns, doorX, doorZ, design.entrance, design.size);
            if (!isFree(corner[0], corner[1], design.size, 1) || land(corner[0], corner[1], design.size, turns, 0, design.size) < 0.72
                    || land(corner[0], corner[1], design.size, turns, design.size - 3, design.size) < 0.9) {
                continue;
            }
            int ground = Math.floorDiv(feet, 2) - 1;
            double natural = land.smooth(corner[0] + design.size / 2, corner[1] + design.size / 2, design.size / 2);
            BrokenLot lot = lot(design, corner[0], corner[1], turns, ground, age);
            if (Math.abs(natural - ground - 1) <= 4.5 && add(lot, PATH, 14)) {
                return lot;
            }
        }
        giveBack(design);
        return null;
    }

    // ---- What holds the small islands

    private void tethers(Rand rand) {
        for (Isle isle : land.isles) {
            boolean lost = map.ages[isle.number()] == 0;
            if (!lost || isle.area() < 30 || isle.area() > 2600 || tethers.size() >= 12) {
                continue;
            }
            double best = 46;
            int[] shore = null;
            for (int dx = -72; dx <= 72; dx += 2) {
                for (int dz = -72; dz <= 72; dz += 2) {
                    int px = isle.x() + dx;
                    int pz = isle.z() + dz;
                    double far = Math.hypot(dx, dz) - isle.room();
                    if (far < best && far > 10 && isLarge(land.isle(px, pz)) && land.inland(px, pz) < 1.5 && lanes.at(px, pz) == Use.FREE) {
                        best = far;
                        shore = new int[]{px, pz};
                    }
                }
            }
            if (shore == null) {
                continue;
            }
            double length = Math.hypot(isle.x() - shore[0], isle.z() - shore[1]);
            double dx = (isle.x() - shore[0]) / length;
            double dz = (isle.z() - shore[1]) / length;
            // From just inside one edge to just inside the other
            double end = length;
            for (double u = 6; u < length; u++) {
                if (land.isle((int) (shore[0] + dx * u), (int) (shore[1] + dz * u)) == isle.number()) {
                    end = Math.min(length, u + 2);
                    break;
                }
            }
            double[] line = {shore[0] + 0.5 - dx * 2, shore[1] + 0.5 - dz * 2, shore[0] + 0.5 + dx * end, shore[1] + 0.5 + dz * end};
            boolean open = true;
            for (double t = 0.15; t < 0.95; t += 0.05) {
                Use here = lanes.at((int) (line[0] + (line[2] - line[0]) * t), (int) (line[1] + (line[3] - line[1]) * t));
                open &= here != Use.BRIDGE && here != Use.CROSSING && here != Use.LOT;
            }
            if (open) {
                int from = middle(line[0], line[1]);
                int to = middle(line[2], line[3]);
                tethers.add(new Tether(line[0], from, line[1], line[2], to, line[3], length * 0.12 + rand.between(0, 2)));
            }
        }
    }

    /** Half way up the side of an island. */
    private int middle(double px, double pz) {
        int bx = (int) Math.floor(px);
        int bz = (int) Math.floor(pz);
        return (land.top(bx, bz) + land.under(bx, bz)) / 2;
    }

    // ---- What came apart

    /** For every column that can be reached from the middle of the city without light, the one before it on the way there, or -1. */
    private int[] ways() {
        int size = land.size;
        int[] back = new int[size * size];
        Arrays.fill(back, -1);
        int[] open = new int[size * size];
        int last = 0;
        int[] door = heart == null ? new int[]{x, z} : heart.doorstep();
        int start = land.index(door[0], door[1]);
        back[start] = start;
        open[last++] = start;
        for (int next = 0; next < last; next++) {
            int px = open[next] % size;
            int pz = open[next] / size;
            for (int[] side : SIDES) {
                int nx = px + side[0];
                int nz = pz + side[1];
                int to = nx + nz * size;
                if (nx < 0 || nz < 0 || nx >= size || nz >= size || back[to] >= 0) {
                    continue;
                }
                Use use = lanes.use[to];
                if (use == Use.STREET || use == Use.PATH || use == Use.SQUARE || use == Use.CROSSING) {
                    back[to] = open[next];
                    open[last++] = to;
                }
            }
        }
        return back;
    }

    boolean isReached(BrokenLot lot, int[] back) {
        int[] door = lot.hangs() ? null : lot.doorstep();
        if (door != null) {
            return land.contains(door[0], door[1]) && back[land.index(door[0], door[1])] >= 0;
        }
        for (int side = 0; side < 4; side++) {
            int[] at = BrokenLot.doorstep(SHAFT, SHAFT * 2 + 1, lot.middleX() - SHAFT, lot.middleZ() - SHAFT, side);
            if (back[land.index(at[0], at[1])] >= 0) {
                return true;
            }
        }
        return false;
    }

    /** Nothing along the way from here to the middle of the city breaks. */
    private void spare(int px, int pz, int[] back) {
        int at = land.index(px, pz);
        int steps = 0;
        while (back[at] >= 0) {
            if (steps++ % 2 == 0) {
                stamp(at % land.size, at / land.size);
            }
            if (back[at] == at) {
                break;
            }
            at = back[at];
        }
        // And from the door of the heart to the needle
        int fromX = at % land.size;
        int fromZ = at / land.size;
        double length = Math.hypot(fromX + land.minX - x, fromZ + land.minZ - z);
        for (double u = 0; u < length; u += 2) {
            stamp((int) Math.round(fromX + (x - land.minX - fromX) * u / length), (int) Math.round(fromZ + (z - land.minZ - fromZ) * u / length));
        }
    }

    private void stamp(int px, int pz) {
        for (int dx = -SPARED; dx <= SPARED; dx++) {
            for (int dz = -SPARED; dz <= SPARED; dz++) {
                int nx = px + dx;
                int nz = pz + dz;
                if (nx >= 0 && nz >= 0 && nx < land.size && nz < land.size) {
                    int to = nx + nz * land.size;
                    spared[to] = (float) Math.min(spared[to], Math.hypot(dx, dz));
                }
            }
        }
    }

    private void zones(Rand rand, int[] back) {
        double angle = rand.between(0, Math.PI * 2);
        int high = heart == null ? 60 : heart.ground;
        zones.add(new Zone(x + Math.cos(angle) * 9, high + 14, z + Math.sin(angle) * 9, 48));
        for (int part = 0; part < PARTS; part++) {
            Zone best = null;
            double most = 2;
            for (int tries = 0; tries < 60; tries++) {
                BrokenLot lot = lots.get(rand.nextInt(lots.size()));
                int px = lot.middleX() + rand.nextInt(21) - 10;
                int pz = lot.middleZ() + rand.nextInt(21) - 10;
                double radius = rand.between(30, 39);
                if (partAt(px, pz) != part || Math.hypot(px - x, pz - z) < 88 || landing != null && Math.hypot(px - landing.x, pz - landing.z) < radius + 22) {
                    continue;
                }
                double score = rand.nextDouble() * 2;
                for (BrokenLot other : lots) {
                    score += Math.hypot(other.middleX() - px, other.middleZ() - pz) < radius ? other.design.size / 12.0 : 0;
                }
                for (Span span : spans) {
                    score += Math.hypot(span.x(span.length / 2) - px, span.z(span.length / 2) - pz) < radius ? 1.5 : 0;
                }
                if (score > most) {
                    most = score;
                    best = new Zone(px, 66, pz, radius);
                }
            }
            if (best != null) {
                zones.add(best);
            }
        }
        if (landing != null) {
            int[] at = closest(landing.x, landing.z);
            if (at != null && back[land.index(at[0], at[1])] >= 0) {
                spare(at[0], at[1], back);
            }
        }
    }

    /** Hides one crystal for each part of the city, in houses that still stand and can be reached. */
    private void crystals(Rand rand, int[] back) {
        List<BrokenLot> places = new ArrayList<>(lots.stream().filter(lot -> lot != heart && isReached(lot, back) && isWhole(lot)).toList());
        Collections.shuffle(places, new Random(rand.nextLong()));
        places.sort(Comparator.comparingInt(lot -> switch (lot.design.type) {
            case "great" -> 0;
            case "dock", "hanging" -> 1;
            case "rim" -> 2;
            case "home_first", "home_second", "home_third" -> 4;
            default -> 3;
        }));
        int[] here = new int[PARTS];
        for (int share = 1; share <= PARTS; share++) {
            for (BrokenLot lot : places) {
                if (Arrays.stream(here).sum() < PARTS && here[lot.part] < share && lot.secret() == null && lot.hide()) {
                    here[lot.part]++;
                    int[] door = lot.hangs() ? closest(lot.middleX(), lot.middleZ()) : lot.doorstep();
                    if (door != null) {
                        spare(door[0], door[1], back);
                    }
                }
            }
        }
    }

    private boolean isWhole(BrokenLot lot) {
        double middle = (lot.bottom() + lot.top()) / 2.0;
        return zones.stream().noneMatch(zone -> Math.hypot(Math.hypot(lot.middleX() - zone.x, lot.middleZ() - zone.z), Math.max(0, Math.abs(middle - zone.y) - 20) * 0.8) < zone.radius + lot.design.size * 0.72);
    }

    // ---- Small things

    private void furnish(Rand rand) {
        for (Lanes.Lane lane : lanes.lanes) {
            if (lane.half() < LANE) {
                continue;
            }
            double wait = 6;
            int side = 1;
            double[] last = lane.points().getFirst();
            for (double[] point : lane.points()) {
                double length = Math.hypot(point[0] - last[0], point[1] - last[1]);
                if (length < 0.8) {
                    continue;
                }
                double dx = (point[0] - last[0]) / length;
                double dz = (point[1] - last[1]) / length;
                last = point;
                wait -= length;
                if (wait <= 0) {
                    int px = (int) Math.floor(point[0] - dz * side * (lane.half() + 1));
                    int pz = (int) Math.floor(point[1] + dx * side * (lane.half() + 1));
                    if (lanes.at(px, pz) == Use.KERB && land.isLand(px, pz) && isApart(px, pz, 9)) {
                        props.add(new Prop(Prop.Kind.LAMP, px, pz, Math.floorDiv(lanes.feet(px, pz), 2) - 1, ageAt(px, pz), turnsTowards(dz * side, -dx * side)));
                        wait = LAMPS;
                        side = -side;
                    }
                }
            }
        }
        for (int tries = 0; tries < 2600; tries++) {
            int px = land.minX + 16 + rand.nextInt(land.size - 32);
            int pz = land.minZ + 16 + rand.nextInt(land.size - 32);
            if (!isLarge(land.isle(px, pz)) || !isFree(px - 1, pz - 1, 3, 1) || Math.hypot(px - city.x(), pz - city.z()) > Crossings.EDGE) {
                continue;
            }
            double inland = land.inland(px, pz);
            int age = ageAt(px, pz);
            if (inland > 2 && inland < 4 && isApart(px, pz, 24)) {
                // A place to sit and look down
                int turns = turnsTowards(land.inland(px - 2, pz) - land.inland(px + 2, pz), land.inland(px, pz - 2) - land.inland(px, pz + 2));
                props.add(new Prop(Prop.Kind.BENCH, px, pz, land.top(px, pz) - 1, age, turns));
            } else if (inland > 4 && isApart(px, pz, 5 + Rand.roll(city.luck(), px >> 5, 12, pz >> 5) * 16)) {
                props.add(new Prop(Prop.Kind.CHORUS, px, pz, land.top(px, pz) - 1, age, 0));
            }
        }
    }

    private boolean isApart(int px, int pz, double room) {
        return props.stream().noneMatch(other -> Math.hypot(other.x - px, other.z - pz) < room);
    }
}
