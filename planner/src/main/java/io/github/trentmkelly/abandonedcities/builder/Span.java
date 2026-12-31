package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Rand;

/**
 * A bridge between two islands of the End. It is measured in {@code u}, the way along it from 0 at one edge to {@code length} at the other,
 * and {@code v}, the distance to the left or right of its middle.
 */
final class Span {

    enum Kind {
        /** One bold leap of stone. */
        ARCH(12, 62),
        /** Hangs from chains between two towers. */
        CHAIN(34, 150),
        /** A closed passage with windows, like those of the towers the game itself has here. */
        GALLERY(18, 110),
        /** Rows of arches whose piers taper off into nothing. */
        PENDANT(40, 150),
        /** Grown instead of built, from three trunks that wind around the way. */
        ROOT(14, 80),
        /** Round slabs, one after the other, each hanging by itself. */
        STEPS(12, 64),
        /** Shops and rooms on both sides, as on the bridges of old towns. */
        HOUSES(30, 80),
        /** Made of light between two pairs of horns, and gone where that went out. */
        LIGHT(24, 150);

        final int shortest;
        final int longest;

        Kind(int shortest, int longest) {
            this.shortest = shortest;
            this.longest = longest;
        }
    }

    /** How far the ends reach into the land. */
    static final int GRIP = 5;
    /** Half the width of the way itself. */
    private static final double WAY = 2.5;
    private static final double RAIL = 3.5;
    private static final int BAY = 13;
    private static final int PAD = 6;
    private static final double SHOPS = 7.5;
    /** No two neighbours on a bridge agreed on a colour. */
    private static final String[] WALLS = {"wall", "trim", "wood", "wall", "paving_2"};

    final Kind kind;
    final double x1;
    final double z1;
    final double length;
    /** Heights of the feet of whoever steps onto it at either end, in halves. */
    final int from;
    final int to;
    final int fromIsle;
    final int toIsle;
    /** Which third of the city its middle is in. */
    final int part;
    private final double dx;
    private final double dz;
    private final Skin skin;
    private final long luck;
    /** Age of the people who built it, which decides how high its passages are. */
    private final int age;

    Span(Kind kind, double x1, double z1, double x2, double z2, int from, int to, int fromIsle, int toIsle, int part, int age, Skin skin, long luck) {
        this.kind = kind;
        this.x1 = x1;
        this.z1 = z1;
        this.length = Math.hypot(x2 - x1, z2 - z1);
        this.dx = (x2 - x1) / length;
        this.dz = (z2 - z1) / length;
        this.from = from;
        this.to = to;
        this.fromIsle = fromIsle;
        this.toIsle = toIsle;
        this.part = part;
        this.age = age;
        this.skin = skin;
        this.luck = luck;
    }

    double u(int x, int z) {
        return (x + 0.5 - x1) * dx + (z + 0.5 - z1) * dz;
    }

    double v(int x, int z) {
        return (x + 0.5 - x1) * -dz + (z + 0.5 - z1) * dx;
    }

    double x(double u) {
        return x1 + dx * u;
    }

    double z(double u) {
        return z1 + dz * u;
    }

    /** How far anything of it is from its middle line. */
    double reach() {
        return kind == Kind.HOUSES ? SHOPS + 1 : kind == Kind.LIGHT || kind == Kind.GALLERY ? 7 : kind == Kind.ROOT || kind == Kind.CHAIN ? 5.5 : 4.5;
    }

    /** True where people walk on it, or on its ends. */
    boolean isWay(double u, double v) {
        return Math.abs(v) <= WAY && u >= -GRIP && u <= length + GRIP;
    }

    /** Height of the feet on the way, in halves. */
    int way(double u) {
        double t = Math.clamp(u / length, 0, 1);
        double bulge = 4 * t * (1 - t);
        double line = from + (to - from) * t;
        double shape = switch (kind) {
            case ARCH -> shape(16, 0.95);
            case CHAIN -> -shape(10, 0.5);
            case PENDANT, HOUSES -> shape(6, 0.4);
            case STEPS -> shape(6, 0.3);
            default -> 0;
        };
        if (kind == Kind.STEPS && u > 1 && u < length - 1) {
            // Each slab is level
            double middle = Math.clamp((Math.floor((u - 1) / PAD) * PAD + 1 + PAD / 2.0) / length, 0, 1);
            return 2 * (int) Math.round((from + (to - from) * middle + shape * 4 * middle * (1 - middle)) / 2);
        }
        return (int) Math.round(line + shape * bulge);
    }

    /** How far the way bulges in the middle, so that nowhere it is steeper than this. */
    private double shape(double most, double steepest) {
        return Math.clamp((steepest - Math.abs(to - from) / length) * length / 4, 0, most);
    }

    /** Draws its part of this chunk. */
    /** Whether any column of the chunk at this corner may belong to it. */
    boolean touches(int minX, int minZ) {
        double u = u(minX + 8, minZ + 8);
        return Math.abs(v(minX + 8, minZ + 8)) <= reach() + 12 && u >= -GRIP - 13 && u <= length + GRIP + 13;
    }

    void draw(Sketch sketch, boolean whole) {
        double half = reach();
        for (int x = sketch.minX; x < sketch.minX + 16; x++) {
            for (int z = sketch.minZ; z < sketch.minZ + 16; z++) {
                double u = u(x, z);
                double v = v(x, z);
                if (Math.abs(v) <= half && u >= -GRIP - 1 && u <= length + GRIP + 1) {
                    column(sketch, x, z, u, v, whole);
                }
            }
        }
    }

    private void column(Sketch s, int x, int z, double u, double v, boolean whole) {
        double a = Math.abs(v);
        int feet = way(u);
        int y = Math.floorDiv(feet, 2) - 1;
        boolean onLand = u < 0 || u > length;
        if (onLand && a <= RAIL) {
            // Clear the way in, and close any gap below it
            for (int up = 1; up <= 5; up++) {
                s.set(x, y + up, z, Decay.AIR);
            }
            for (int down = 1; down < 9; down++) {
                s.add(x, y - down, z, block("foundation"));
            }
            step(s, x, z, feet, block(a <= WAY ? "paving" : "trim"), "trim_slab");
        }
        double roll = Rand.roll(luck, x, 0, z);
        switch (kind) {
            case ARCH -> arch(s, x, z, u, a, feet, y, whole);
            case CHAIN -> chain(s, x, z, u, a, feet, y, whole);
            case GALLERY -> gallery(s, x, z, u, v, y, feet, whole);
            case PENDANT -> pendant(s, x, z, u, a, feet, y, whole);
            case ROOT -> root(s, x, z, u, v, feet, y);
            case STEPS -> steps(s, x, z, u, v, y, whole);
            case HOUSES -> houses(s, x, z, u, v, feet, y, whole);
            case LIGHT -> light(s, x, z, u, a, y, whole, roll);
        }
    }

    private String block(String role) {
        return skin.block(role);
    }

    private String lamp(boolean whole, int x, int y, int z) {
        return BrokenLot.lamp(whole, Rand.roll(luck, x, y, z));
    }

    /** One column of a surface to walk on, whose height is given in halves. */
    private void step(Sketch s, int x, int z, int feet, String full, String slab) {
        int y = Math.floorDiv(feet, 2) - 1;
        s.set(x, y, z, full);
        if (Math.floorMod(feet, 2) == 1) {
            s.set(x, y + 1, z, block(slab + "[type=bottom]"));
        }
    }

    private boolean isOver(double u) {
        return u >= 0 && u <= length;
    }

    /** Low walls with a post now and then, and a light on every other post. */
    private void parapet(Sketch s, int x, int z, double u, double a, int feet, boolean whole, int every) {
        if (a <= WAY || a > RAIL || !isOver(u)) {
            return;
        }
        int y = Math.floorDiv(feet + 1, 2);
        double off = Math.floorMod((long) Math.floor(u), every);
        boolean post = off == 0;
        s.set(x, y, z, post ? block("accent") : block("trim_wall"));
        if (post && Math.floorMod((long) Math.floor(u / every), 2) == 0) {
            s.set(x, y + 1, z, block("trim_wall"));
            s.set(x, y + 2, z, lamp(whole, x, y, z));
        } else if (post) {
            s.set(x, y + 1, z, block("trim_slab[type=bottom]"));
        }
    }

    private void arch(Sketch s, int x, int z, double u, double a, int feet, int y, boolean whole) {
        if (a > RAIL || !isOver(u)) {
            return;
        }
        step(s, x, z, feet, block(a <= WAY ? "paving" : "trim"), "paving_slab");
        s.set(x, y - 1, z, block("foundation"));
        parapet(s, x, z, u, a, feet, whole, 5);
        if (a > 3.2) {
            return;
        }
        double t = u / length;
        double depth = Math.clamp(length * 0.34, 6, 20);
        double spring = (from + (to - from) * t) / 2.0 - 1 - depth;
        double crown = way(length / 2) / 2.0 - 3;
        double inner = spring + (crown - spring) * Math.sqrt(Math.max(0, 1 - (2 * t - 1) * (2 * t - 1)));
        // Steep near its feet, so the ring has to be higher there to stay closed
        double thick = 1.6 + Math.min(7, 2.4 * Math.abs(2 * t - 1) / Math.sqrt(Math.max(0.02, 1 - (2 * t - 1) * (2 * t - 1))));
        for (int at = (int) Math.floor(inner); at < y - 1; at++) {
            boolean ring = at <= inner + thick;
            boolean pier = Math.floorMod((long) Math.floor(u - length / 2 + 3), 7) < 2;
            boolean arcade = at >= y - 3;
            if (ring || pier || arcade) {
                s.set(x, at, z, block(ring ? a > 2.2 ? "trim" : "wall" : pier ? "wall" : "accent"));
            }
        }
    }

    private void chain(Sketch s, int x, int z, double u, double a, int feet, int y, boolean whole) {
        double t = u / length;
        double tall = 9 + length * 0.12;
        double off = Math.min(Math.abs(u - 2), Math.abs(u - length + 2));
        int base = Math.floorDiv(way(u < length / 2 ? 0 : length), 2);
        if (isOver(u) && a <= WAY) {
            boolean plank = Math.floorMod((long) Math.floor(u), 6) != 5;
            step(s, x, z, feet, block(plank ? "floor" : "trim"), plank ? "wood_slab" : "trim_slab");
        }
        if (isOver(u) && a > WAY && a <= RAIL) {
            double from = Math.floor(u) / length * 2 - 1;
            double to = (Math.floor(u) + 1) / length * 2 - 1;
            double low = Math.min(from * from, to * to);
            double high = Math.max(from * from, to * to);
            int cable = (int) Math.round(y + 3.5 + (base + tall - y - 3.5) * low);
            int above = Math.max(cable, (int) Math.round(y + 3.5 + (base + tall - y - 3.5) * high) - 1);
            for (int at = cable; at <= above; at++) {
                s.set(x, at, z, block("accent"));
            }
            s.set(x, y, z, block("trim"));
            boolean hanger = Math.floorMod((long) Math.floor(u), 3) == 1;
            if (hanger) {
                for (int at = y + 1; at < cable; at++) {
                    s.set(x, at, z, "iron_chain[axis=y]");
                }
            } else {
                s.set(x, y + 1, z, block("wood_fence"));
            }
        }
        if (off <= 1.6 && a > 2.2 && a <= 5) {
            double slim = a > 4 || off > 1 ? 1 : 0;
            int foot = (int) (base - 14 + (off + Math.abs(a - 3.6)) * 3);
            for (int at = foot; at <= base + tall + 2 - slim * 3; at++) {
                boolean band = at == base + 5 || at >= base + tall && slim == 0;
                s.set(x, at, z, block(at < base ? "foundation" : band ? "trim" : slim > 0 ? "accent" : "wall"));
            }
            if (slim == 0 && off <= 0.6 && Math.abs(a - 3.6) <= 0.55) {
                int crown = (int) (base + tall) + 3;
                s.set(x, crown, z, lamp(whole, x, crown, z));
                s.set(x, crown + 1, z, "end_rod[facing=up]");
            }
        } else if (off <= 0.8 && a <= 2.2) {
            int beam = (int) (base + tall) - 1;
            s.set(x, beam, z, block("trim"));
            s.set(x, beam + 1, z, block("roof"));
            s.set(x, beam + 2, z, block("roof_slab[type=bottom]"));
            if (a <= 0.6) {
                s.set(x, beam - 1, z, "iron_chain[axis=y]");
                s.set(x, beam - 2, z, lamp(whole, x, beam, z));
            }
        }
        if (t < 0 || t > 1) {
            // The chains go down into the ground behind the towers
            double back = u < 0 ? -u : u - length;
            if (a > WAY && a <= RAIL) {
                int at = (int) Math.round(base + tall - (back + 2) * (tall + 2) / (GRIP + 2));
                for (int more = 0; more < 3; more++) {
                    s.set(x, Math.max(base, at + more), z, block("accent"));
                }
            }
        }
    }

    private void gallery(Sketch s, int x, int z, double u, double v, int y, int feet, boolean whole) {
        double a = Math.abs(v);
        int high = 3 + age;
        double middle = u - length / 2;
        double round = length > 46 ? Math.hypot(middle, v) : 99;
        if (u < -1 || u > length + 1) {
            return;
        }
        int floor = Math.floorDiv(feet, 2) - 1;
        if (round <= 6.6) {
            // A round room to rest in, half way, with a point below it
            boolean wall = round > 5.6;
            boolean way = a <= 1.6;
            int level = Math.floorDiv(way(length / 2), 2) - 1;
            s.set(x, level, z, block(round > 4.6 ? "trim" : round < 1.2 ? "accent" : "paving"));
            for (int down = 1; down <= 9; down++) {
                if (round <= 6.4 * Math.pow(1 - down / 10.0, 0.75)) {
                    s.set(x, level - down, z, block(down == 1 ? "foundation" : down % 3 == 0 ? "accent" : "wall"));
                }
            }
            if (round < 0.8) {
                s.set(x, level - 10, z, lamp(whole, x, level, z));
                s.set(x, level - 11, z, "end_rod[facing=down]");
            }
            for (int up = 1; up <= high + 1; up++) {
                double angle = Math.toDegrees(Math.atan2(v, middle));
                boolean mullion = Math.floorMod((long) Math.floor(angle), 40) < 9;
                boolean open = way && up <= high;
                s.set(x, level + up, z, !wall || open ? Decay.AIR : up == 1 || up > high || mullion ? block("wall") : "purple_stained_glass");
            }
            for (int up = 0; up <= 4; up++) {
                double shell = 6.6 * Math.cos(Math.min(1, up / 4.6) * Math.PI / 2);
                if (round <= shell && (up == 4 || round > shell - 2.2)) {
                    s.set(x, level + high + 2 + up, z, block(up == 0 ? "trim" : "roof"));
                }
            }
            if (round < 0.8) {
                s.set(x, level + high + 6, z, lamp(whole, x, level + 9, z));
                s.set(x, level + high + 7, z, "end_rod[facing=up]");
            } else if (round > 4.4 && !wall && !way) {
                s.set(x, level + 1, z, block("trim_slab[type=bottom]"));
            }
            return;
        }
        if (a > 4.6) {
            return;
        }
        double beat = Math.floorMod((long) Math.floor(middle + 800), 8);
        boolean rib = beat < 2;
        boolean gate = u < 0.5 || u > length - 0.5;
        if (a > RAIL) {
            // Ribs stand out from the walls and meet below
            for (int up = -2; up <= high && rib && !gate; up++) {
                s.set(x, floor + up, z, up == high ? block("trim_slab[type=bottom]") : block("trim"));
            }
            return;
        }
        int keel = rib ? 4 : 2;
        for (int down = 1; down <= keel; down++) {
            if (a <= RAIL - (down - 1) * 0.9) {
                s.add(x, floor - down, z, block(down == 1 ? "foundation" : "trim"));
            }
        }
        if (a <= WAY) {
            step(s, x, z, feet, block(a <= 0.5 ? "accent" : "paving"), "paving_slab");
            int from = Math.floorDiv(feet + 1, 2);
            for (int at = from; at <= floor + high; at++) {
                s.set(x, at, z, Decay.AIR);
            }
        } else {
            s.set(x, floor, z, block("trim"));
            for (int up = 1; up <= high; up++) {
                s.set(x, floor + up, z, rib || up == 1 || gate ? block(rib ? "accent" : "wall") : "purple_stained_glass");
            }
        }
        s.set(x, floor + high + 1, z, block(a > WAY ? "trim" : "roof"));
        if (Math.floorMod(feet, 2) == 1 && a <= WAY) {
            s.set(x, floor + high + 1, z, Decay.AIR);
        }
        if (a <= 2.6) {
            s.set(x, floor + high + 2, z, a <= 1.5 ? block("roof") : block("roof_slab[type=bottom]"));
        }
        if (a <= 0.5) {
            s.set(x, floor + high + 3, z, rib ? block("trim") : block("roof_slab[type=bottom]"));
        }
        if (rib && a <= 0.5 && beat == 0) {
            s.set(x, floor + high + 2, z, block("roof"));
            s.set(x, floor + high + 1, z, lamp(whole, x, floor, z));
        }
    }

    private void pendant(Sketch s, int x, int z, double u, double a, int feet, int y, boolean whole) {
        if (a > RAIL || !isOver(u)) {
            return;
        }
        step(s, x, z, feet, block(a <= WAY ? "paving" : "trim"), "paving_slab");
        s.set(x, y - 1, z, block("trim"));
        parapet(s, x, z, u, a, feet, whole, BAY / 2);
        piers(s, x, z, u, a, y, RAIL, whole);
    }

    /** Arches, and piers that grow thinner downwards until nothing is left of them. */
    private void piers(Sketch s, int x, int z, double u, double a, int y, double half, boolean whole) {
        int bays = Math.max(2, (int) Math.round(length / BAY));
        double bay = length / bays;
        int number = (int) Math.round(u / bay);
        double off = Math.abs(u - number * bay);
        boolean shore = number == 0 || number == bays;
        double reach = (shore ? 10 : 15 + Rand.roll(luck, number, 5, 0) * 11);
        double radius = bay / 2 - 1.8;
        // Between two piers the vault is highest in the middle
        double vault = off > 1.8 ? 1.5 + (radius - Math.sqrt(Math.max(0, radius * radius - (off - 1.8 - radius) * (off - 1.8 - radius)))) : 99;
        for (int down = 2; down <= reach + 2; down++) {
            double t = Math.min(1, (down - 2) / reach);
            double slim = Math.pow(1 - t, 0.95);
            boolean pier = off <= 0.35 + 1.75 * slim && a <= 0.35 + (half - 0.5) * Math.pow(slim, 1.4);
            boolean arch = down <= vault && a <= half - 0.4;
            if (pier || arch) {
                s.set(x, y - down, z, block(pier && Math.floorMod(down, 6) == 0 ? "trim" : arch && !pier && down + 1 > vault ? "trim" : "wall"));
            }
        }
        if (off <= 0.5 && a <= 0.5) {
            int tip = y - (int) reach - 3;
            s.add(x, tip, z, lamp(whole, x, tip, z));
            s.add(x, tip - 1, z, "end_rod[facing=down]");
        }
    }

    private void root(Sketch s, int x, int z, double u, double v, int feet, int y) {
        double a = Math.abs(v);
        if (isOver(u) && a <= WAY) {
            double roll = Rand.roll(luck, x, 1, z);
            step(s, x, z, feet, roll < 0.55 ? block("wood") : roll < 0.8 ? "purple_terracotta" : "magenta_terracotta", "wood_slab");
        }
        if (isOver(u) && a > WAY && a <= RAIL) {
            s.set(x, y, z, "purple_terracotta");
            s.set(x, y + 1, z, block("wood_fence"));
        }
        double grip = u < 0 ? -u : u > length ? u - length : 0;
        for (int strand = 0; strand < 3; strand++) {
            double turn = u * Math.PI * 2 / 24 + strand * Math.PI * 2 / 3 + Rand.roll(luck, 3, 3, 3) * 6;
            // Spreads out where it takes hold of the land
            double wide = 3.3 + grip * 0.4;
            double middleV = wide * Math.cos(turn);
            double middleY = y + 0.8 + 4.1 * Math.sin(turn) - grip * 0.9;
            double thick = 1.25 + 0.25 * Math.sin(u * 0.7 + strand);
            for (int at = (int) Math.floor(middleY - 3); at <= middleY + 3; at++) {
                if (Math.hypot(v - middleV, at + 0.5 - middleY - 0.5) <= thick && !(a <= WAY && at >= y && at <= y + 3)) {
                    double roll = Rand.roll(luck, x, at, z);
                    s.set(x, at, z, roll < 0.62 ? "purple_terracotta" : roll < 0.9 ? "magenta_terracotta" : roll < 0.93 ? "crying_obsidian" : "purpur_block");
                }
            }
        }
    }

    private void steps(Sketch s, int x, int z, double u, double v, int y, boolean whole) {
        if (!isOver(u)) {
            return;
        }
        double a = Math.abs(v);
        int number = (int) Math.floor((u - 1) / PAD);
        double middle = 1 + number * PAD + PAD / 2.0;
        if (u <= 1 || u >= length - 1 || middle + 1 > length) {
            if (a <= WAY) {
                s.set(x, y, z, block("paving"));
                s.set(x, y - 1, z, block("foundation"));
            }
            return;
        }
        double side = (number & 1) == 0 ? 0.8 : -0.8;
        double round = Math.hypot(u - middle, v - side);
        if (round <= 3.1) {
            s.set(x, y, z, block(round > 2.3 ? "trim" : "paving"));
        } else if (a <= 1.2) {
            s.set(x, y, z, whole ? "magenta_stained_glass" : "purple_stained_glass");
        }
        for (int down = 1; down <= 4; down++) {
            if (round <= 2.7 - down * 0.65) {
                s.set(x, y - down, z, block(down == 1 ? "foundation" : "wall"));
            }
        }
        if (round <= 0.72) {
            s.add(x, y - 4, z, lamp(whole, x, y, z));
            s.add(x, y - 5, z, "end_rod[facing=down]");
        }
        if (round > 2.3 && round <= 3.1 && a > 1.6 && Math.abs(u - middle) <= 0.5) {
            s.set(x, y + 1, z, block("trim_wall"));
            s.set(x, y + 2, z, (number + (v > 0 ? 1 : 0)) % 2 == 0 ? lamp(whole, x, y, z) : block("trim_slab[type=bottom]"));
        }
    }

    private void houses(Sketch s, int x, int z, double u, double v, int feet, int y, boolean whole) {
        double a = Math.abs(v);
        if (!isOver(u)) {
            return;
        }
        if (a <= WAY) {
            step(s, x, z, feet, block(a <= 0.5 ? "paving_2" : "paving"), "paving_slab");
        } else if (a <= SHOPS) {
            s.set(x, y, z, block("floor"));
        } else {
            return;
        }
        s.set(x, y - 1, z, block("trim"));
        piers(s, x, z, u, a, y, SHOPS, whole);
        double inset = 5;
        if (u < inset || u > length - inset) {
            // Open terraces at both ends
            if (a > SHOPS - 1) {
                s.set(x, y + 1, z, block("trim_wall"));
            }
            return;
        }
        double room = 9;
        int shop = (int) Math.floor((u - inset) / room);
        double in = u - inset - shop * room;
        boolean last = inset + (shop + 1) * room > length - inset;
        int side = v > 0 ? 1 : 0;
        double kind = Rand.roll(luck, shop, side, 9);
        if (last || kind < 0.16) {
            // A gap with a view
            if (a > SHOPS - 1) {
                s.set(x, y + 1, z, block("trim_wall"));
            } else if (a > WAY + 2 && a <= WAY + 3 && in > 2 && in < room - 2) {
                s.set(x, y + 1, z, block("trim_slab[type=bottom]"));
            }
            return;
        }
        if (a <= WAY) {
            // Now and then the storeys meet above the street
            int beam = y + 9 + (int) (Rand.roll(luck, shop, 4, 4) * 2);
            if (in < 1) {
                s.set(x, y + 6, z, block("wood_beam[axis=y]"));
            } else if (shop % 3 == 1) {
                s.set(x, y + 7, z, block("floor"));
                s.set(x, beam + 1, z, block("roof"));
                if (in < 2 || in >= room - 1) {
                    for (int at = y + 8; at <= beam; at++) {
                        s.set(x, at, z, at == y + 9 ? "magenta_stained_glass" : block("wall"));
                    }
                }
            }
            return;
        }
        int storeys = kind < 0.55 ? 1 : 2;
        int eaves = y + 6 + (storeys - 1) * 5;
        boolean front = a <= WAY + 1;
        boolean back = a > SHOPS - 1;
        boolean between = in < 1;
        for (int at = y + 1; at <= eaves; at++) {
            int up = (at - y - 1) % 6 + (at > y + 6 ? 1 : 0);
            boolean level = at == y + 6 && storeys > 1;
            boolean pane = up >= 2 && up <= 3 && in >= 2 && in < room - 1 && (long) in % 3 != 1;
            boolean door = front && at <= y + 3 && in >= 4 && in < 6;
            String wall = block(WALLS[(int) (kind * 300) % WALLS.length]);
            String here = level ? block("floor") : between ? block("accent") : front ? door ? Decay.AIR : pane ? "magenta_stained_glass" : wall
                    : back ? pane ? "purple_stained_glass" : wall : Decay.AIR;
            s.set(x, at, z, here);
        }
        s.set(x, eaves + 1, z, block("roof"));
        double ridge = Math.abs(a - (WAY + SHOPS) / 2);
        if (ridge <= 1.6) {
            s.set(x, eaves + 2, z, block("roof"));
            s.set(x, eaves + 3, z, block("roof_slab[type=bottom]"));
        } else {
            s.set(x, eaves + 2, z, block("roof_slab[type=bottom]"));
        }
        if (!between && !front && !back) {
            furnish(s, x, z, in, a, y, room, kind, whole);
        }
    }

    /** What is left of a shop. */
    private void furnish(Sketch s, int x, int z, double in, double a, int y, double room, double kind, boolean whole) {
        boolean wall = a > SHOPS - 2;
        double roll = Rand.roll(luck, x, 2, z);
        if (in > 4 && in < 5 && a > 4.5 && a < 5.5) {
            s.set(x, y + 5, z, lamp(whole, x, y, z));
        }
        if (wall && in >= room - 2) {
            s.set(x, y + 1, z, Building.LOOT + "end/cargo[facing=" + facing() + "]");
        } else if (wall && roll < 0.6) {
            s.set(x, y + 1, z, kind * 100 % 1 < 0.35 ? "magenta_shulker_box" : kind * 100 % 1 < 0.7 ? "chiseled_bookshelf[facing=" + facing() + "]" : block("wood_slab[type=top]"));
        } else if (in >= 6 && in < 7 && a <= SHOPS - 2.5) {
            s.set(x, y + 1, z, block("trim_slab[type=top]"));
        }
    }

    /** Along the bridge, so that whatever stands against a wall never faces it. */
    private String facing() {
        return Math.abs(dx) > Math.abs(dz) ? dx > 0 ? "west" : "east" : dz > 0 ? "north" : "south";
    }

    private void light(Sketch s, int x, int z, double u, double a, int y, boolean whole, double roll) {
        double shore = Math.min(u, length - u);
        double tall = 17;
        // Two horns on each side, bent towards each other
        for (int up = -10; up <= tall; up++) {
            double t = Math.max(0, up / tall);
            double middleA = up < 0 ? 4 + up * 0.12 : 4 + 1.9 * Math.sin(t * Math.PI * 0.9) - t * 1.6;
            double middleU = up < 0 ? -0.5 : -0.5 + t * t * 6.5;
            double thick = up < 0 ? 1.5 + up * 0.08 : 1.6 * (1 - t) + 0.55;
            if (Math.hypot(a - middleA, shore - middleU) <= thick && !(a <= WAY && up > -1 && up < 5)) {
                s.set(x, y + up, z, t > 0.86 ? "crying_obsidian" : up == 6 || up == 11 ? block("accent") : block("wall"));
            }
        }
        if (!isOver(u)) {
            return;
        }
        if (shore <= 3.5 && a <= WAY) {
            s.set(x, y, z, shore > 2.5 ? a <= 1.5 ? lamp(whole, x, y, z) : block("accent") : block("paving"));
            s.set(x, y - 1, z, block("foundation"));
            return;
        }
        if (whole) {
            if (a <= WAY) {
                boolean seam = a <= 0.5 && Math.floorMod((long) Math.floor(u), 4) == 0;
                s.set(x, y, z, seam ? Skin.LAMP + "[axis=y]" : a > 1.5 ? "purple_stained_glass" : "magenta_stained_glass");
            } else if (a <= RAIL && Math.floorMod((long) Math.floor(u), 5) == 0) {
                s.set(x, y, z, "purple_stained_glass");
                s.set(x, y + 1, z, "end_rod[facing=up]");
            } else if (a <= RAIL) {
                s.set(x, y, z, "purple_stained_glass");
                s.set(x, y + 1, z, "magenta_stained_glass_pane");
            }
        } else if (a <= WAY && roll < 0.5 * Math.pow(Math.max(0, 1 - shore / 13), 1.5)) {
            // Splinters of it are still there, next to the horns
            s.set(x, y + (roll * 40 % 1 < 0.25 ? 1 : 0), z, roll * 90 % 1 < 0.5 ? "purple_stained_glass" : "magenta_stained_glass");
        }
    }
}
