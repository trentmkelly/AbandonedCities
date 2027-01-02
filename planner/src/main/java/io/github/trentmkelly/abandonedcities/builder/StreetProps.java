package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Street;
import io.github.trentmkelly.abandonedcities.planner.Street.Kind;
import io.github.trentmkelly.abandonedcities.planner.Street.Vec;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Lamps, wrecked cars, trees and benches: small things that stand along streets, placed once for the whole city. */
final class StreetProps {

    private static final int REACH = 5;
    /** The same for the widest craters. */
    private static final int BLAST_REACH = 8;
    private static final String[] PAINT = {"white", "light_gray", "gray", "black", "red", "blue", "yellow", "green", "brown", "orange"};

    private static final String[] DARK_PAINT = {"black", "red", "gray", "black", "brown", "purple", "red", "orange"};

    enum Type { LAMP, CAR, TREE, BENCH, BARRICADE, CRATER, BLAST }

    /** @param side  the direction it faces: north, east, south, west */
    record Prop(Type type, int x, int z, int side, int variant) {
    }

    private final Site site;
    private final Map<Long, List<Prop>> byChunk = new HashMap<>();
    /** Craters that no ending made, but the {@link Mood}. */
    private final List<Prop> blasts = new ArrayList<>();

    StreetProps(Site site) {
        this.site = site;
        if (site.decay.damage > Mood.RUINED) {
            blast(Rand.at(site.seed, "blasts", 0, 0));
        }
        Rand rand = Rand.at(site.seed, "props", 0, 0);
        for (Street street : site.layout.streets()) {
            if (street.kind() != Kind.CANAL && street.kind() != Kind.LANE) {
                line(rand, street);
            }
        }
    }

    /** Apart from everything else, so that all of that stands where it does in a city with less damage. */
    private void blast(Rand rand) {
        double spacing = Mood.at(site.decay.damage, 0, 0, 0, 0, 52, 32, 22);
        for (Street street : site.layout.streets()) {
            if (street.kind() == Kind.CANAL) {
                continue;
            }
            double next = rand.between(4, spacing);
            double along = 0;
            for (int i = 1; i < street.points().size(); i++) {
                Vec a = street.points().get(i - 1);
                Vec b = street.points().get(i);
                double length = Math.hypot(b.x() - a.x(), b.z() - a.z());
                for (; next < along + length; next += rand.between(0.5, 1.5) * spacing) {
                    double t = (next - along) / length;
                    Prop blast = new Prop(Type.BLAST, (int) Math.floor(a.x() + (b.x() - a.x()) * t + rand.between(-9, 9)),
                            (int) Math.floor(a.z() + (b.z() - a.z()) * t + rand.between(-9, 9)), 0, rand.nextInt(1000));
                    if (!site.layout.plan().isWater(blast.x, blast.z)) {
                        blasts.add(blast);
                        add(blast);
                    }
                }
                along += length;
            }
        }
    }

    private static double radius(Prop crater) {
        return crater.type == Type.BLAST ? 3 + crater.variant % 4 : 2.5 + crater.variant % 3;
    }

    private void line(Rand rand, Street street) {
        Kind kind = street.kind();
        boolean trees = kind.ordinal() >= Kind.AVENUE.ordinal() && kind != Kind.HIGHWAY && rand.chance(0.7);
        double kerb = kind.width / 2.0;
        double next = rand.between(4, 14);
        double along = 0;
        int count = 0;
        for (int i = 1; i < street.points().size(); i++) {
            Vec a = street.points().get(i - 1);
            Vec b = street.points().get(i);
            double length = Math.hypot(b.x() - a.x(), b.z() - a.z());
            while (next < along + length) {
                double t = (next - along) / length;
                double dx = (b.x() - a.x()) / length;
                double dz = (b.z() - a.z()) / length;
                double x = a.x() + (b.x() - a.x()) * t;
                double z = a.z() + (b.z() - a.z()) * t;
                int hand = count % 2 == 0 ? 1 : -1;
                double off = (kerb + 0.6) * hand;
                int facing = side(dz * hand, -dx * hand);
                onPavement(count % 3 == 2 && trees ? Type.TREE : Type.LAMP, x - dz * off, z + dx * off, facing, rand);
                if (rand.chance(0.25)) {
                    onPavement(Type.BENCH, x - dz * -off, z + dx * -off, side(-dz * hand, dx * hand), rand);
                }
                if (rand.chance(kind == Kind.STREET ? 0.3 : 0.55)) {
                    double lane = rand.between(0.5, Math.max(0.6, kerb - 1.5)) * (rand.chance(0.5) ? 1 : -1);
                    add(new Prop(Type.CAR, (int) Math.floor(x - dz * lane), (int) Math.floor(z + dx * lane), side(dx, dz), rand.nextInt(1000)));
                }
                if (site.identity.ending().id().equals("quarantine") && rand.chance(0.05)) {
                    add(new Prop(Type.BARRICADE, (int) Math.floor(x), (int) Math.floor(z), side(dx, dz), rand.nextInt(1000)));
                }
                if (site.identity.ending().value("craters", 0) > 0 && rand.chance(0.16)) {
                    add(new Prop(Type.CRATER, (int) Math.floor(x + rand.between(-6, 6)), (int) Math.floor(z + rand.between(-6, 6)), 0, rand.nextInt(1000)));
                }
                count++;
                next += rand.between(9, 13);
            }
            along += length;
        }
    }

    private void onPavement(Type type, double x, double z, int side, Rand rand) {
        Prop prop = new Prop(type, (int) Math.floor(x), (int) Math.floor(z), side, rand.nextInt(1000));
        if (site.layout.lots().isPavement(prop.x, prop.z)) {
            add(prop);
        }
    }

    private void add(Prop prop) {
        // Chosen all the same, so that everything else stands where it does in the ruined city
        if (site.decay.intact && (prop.type == Type.BARRICADE || prop.type == Type.CRATER)) {
            return;
        }
        for (Prop blast : blasts) {
            // Nothing floats above the holes
            if (prop.type != Type.CRATER && prop.type != Type.BLAST && Math.hypot(prop.x - blast.x, prop.z - blast.z) < radius(blast) + (prop.type == Type.CAR ? 2.5 : 1)) {
                return;
            }
        }
        int reach = prop.type == Type.BLAST ? BLAST_REACH : REACH;
        for (int cx = prop.x - reach >> 4; cx <= prop.x + reach >> 4; cx++) {
            for (int cz = prop.z - reach >> 4; cz <= prop.z + reach >> 4; cz++) {
                byChunk.computeIfAbsent(((long) cx << 32) ^ (cz & 0xffffffffL), k -> new ArrayList<>()).add(prop);
            }
        }
    }

    private static int side(double dx, double dz) {
        return Math.abs(dx) > Math.abs(dz) ? dx > 0 ? 1 : 3 : dz > 0 ? 2 : 0;
    }

    void build(Canvas canvas) {
        LotMap lots = site.layout.lots();
        for (Prop prop : byChunk.getOrDefault(((long) (canvas.minX() >> 4) << 32) ^ ((canvas.minZ() >> 4) & 0xffffffffL), List.of())) {
            int halves = site.ground.halves(prop.x, prop.z);
            switch (prop.type) {
                case LAMP -> lamp(canvas, prop, Math.ceilDiv(halves + 1, 2));
                case BENCH -> {
                    if (prop.variant % 2 < site.decay.damage - Mood.BATTERED) {
                        continue;
                    }
                    int y = Math.ceilDiv(halves + 1, 2);
                    canvas.set(prop.x, y, prop.z, site.palette.wood() + "_stairs[facing=" + NAMES[(prop.side + 2) % 4] + "]");
                    clear(canvas, prop.x, y + 1, prop.z);
                }
                case TREE -> tree(canvas, prop, Math.ceilDiv(halves + 1, 2));
                case CAR -> car(canvas, prop, lots);
                case BARRICADE -> barricade(canvas, prop, lots);
                case CRATER, BLAST -> {
                    // Dug by the street itself, since it changes the ground
                }
            }
        }
    }

    /** How deep a crater is here, in blocks; 0 for none. */
    int craterAt(Canvas canvas, int x, int z) {
        if (!site.decay.craters) {
            return 0;
        }
        double deepest = 0;
        for (Prop prop : byChunk.getOrDefault(((long) (canvas.minX() >> 4) << 32) ^ ((canvas.minZ() >> 4) & 0xffffffffL), List.of())) {
            if (prop.type == Type.CRATER || prop.type == Type.BLAST) {
                double distance = Math.hypot(x - prop.x, z - prop.z) + site.decay.patch(x * 2, z * 2) - 0.5;
                deepest = Math.max(deepest, prop.type == Type.BLAST ? Math.min(5, radius(prop) - distance) : Math.min(4, (radius(prop) - distance) * 1.1));
            }
        }
        return (int) Math.round(deepest);
    }

    private static final String[] NAMES = {"north", "east", "south", "west"};
    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};

    private void lamp(Canvas canvas, Prop prop, int y) {
        int height = prop.variant % 28 < Mood.at(site.decay.damage, 0, 1, 2, 0, 12, 20, 25) || site.decay.damage >= Mood.RUINED && prop.variant % 7 == 0 ? 1 + prop.variant % 3 : 5;
        for (int i = 0; i < height; i++) {
            canvas.set(prop.x, y + i, prop.z, i == 0 ? "polished_blackstone_wall" : "iron_bars");
        }
        clear(canvas, prop.x, y + height, prop.z);
        if (height == 5) {
            int dx = SIDES[prop.side][0];
            int dz = SIDES[prop.side][1];
            canvas.set(prop.x, y + 5, prop.z, "smooth_stone_slab");
            canvas.set(prop.x + dx, y + 5, prop.z + dz, "smooth_stone_slab");
            // Some still work, which is worse
            canvas.set(prop.x + dx, y + 4, prop.z + dz, prop.variant < site.decay.lights * 1000 ? "lantern[hanging=true]" : "iron_chain");
        }
    }

    private void tree(Canvas canvas, Prop prop, int y) {
        String wood = site.palette.wood();
        int damage = site.decay.damage;
        boolean alive = damage <= Mood.DESERTED || damage <= Mood.BATTERED && site.identity.ending().value("plants", 0.1) > 0.3;
        boolean stump = prop.variant % 3 < damage - Mood.BATTERED || damage == Mood.RUBBLE;
        int height = stump ? 1 + prop.variant % 3 : 4 + prop.variant % 3;
        canvas.set(prop.x, y - 1, prop.z, "rooted_dirt");
        for (int i = 0; i < height; i++) {
            canvas.set(prop.x, y + i, prop.z, alive ? wood + "_log" : "stripped_" + wood + "_log");
        }
        for (int dx = -2; dx <= 2 && !stump; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                for (int dy = -1; dy <= 2; dy++) {
                    int px = prop.x + dx;
                    int pz = prop.z + dz;
                    double far = Math.sqrt(dx * dx + dz * dz + dy * dy * 1.6);
                    boolean trunk = dx == 0 && dz == 0 && dy < 0;
                    if (!trunk && far < 2.6 && site.decay.roll(px, dy, pz) < (alive ? 0.85 : 0.12) && site.structure(site.layout.lots().lotAt(px, pz)) == null) {
                        canvas.set(px, y + height + dy, pz, wood + "_leaves[persistent=true]");
                    }
                }
            }
        }
    }

    /** Removes any drift from the top of something. */
    private static void clear(Canvas canvas, int x, int from, int z) {
        for (int y = from; y < from + 3; y++) {
            canvas.set(x, y, z, Decay.AIR);
        }
    }

    /** Two blocks wide and four long, with rust where the paint gave up. */
    private void car(Canvas canvas, Prop prop, LotMap lots) {
        int dx = SIDES[prop.side][0];
        int dz = SIDES[prop.side][1];
        for (int i = -2; i < 2; i++) {
            for (int j = 0; j < 2; j++) {
                if (lots.roadAt(prop.x + dx * i - dz * j, prop.z + dz * i + dx * j) == null) {
                    return;
                }
            }
        }
        int y = Math.ceilDiv(site.ground.halves(prop.x, prop.z), 2);
        wreck(canvas, prop.x, prop.z, prop.side, prop.variant, y, site.layout.cavern() == null ? PAINT : DARK_PAINT, site.decay.damage <= Mood.DESERTED,
                site.decay.soot > 0.5 || prop.variant % 11 < Mood.at(site.decay.damage, 0, 0, 1, 1, 3, 7, 11), site.decay::roll);
    }

    interface Dice {
        double roll(int x, int y, int z);
    }

    /** @param y  the first free height above the road */
    static void wreck(Canvas canvas, int atX, int atZ, int side, int variant, int y, String[] paints, boolean intact, boolean charred, Dice dice) {
        int dx = SIDES[side][0];
        int dz = SIDES[side][1];
        String paint = paints[variant % paints.length];
        boolean burnt = !intact && charred;
        for (int i = -2; i < 2; i++) {
            for (int j = 0; j < 2; j++) {
                int x = atX + dx * i - dz * j;
                int z = atZ + dz * i + dx * j;
                double roll = intact ? 1 : dice.roll(x, 3, z);
                String body = burnt ? "black" : roll < 0.22 ? "brown" : paint;
                boolean end = i == -2 || i == 1;
                canvas.set(x, y, z, end ? body + "_concrete_stairs[facing=" + NAMES[i == 1 ? (side + 2) % 4 : side] + "]" : body + "_concrete");
                // Snow that lay here would float above the bonnet
                clear(canvas, x, y + 1, z);
                if (!end) {
                    canvas.set(x, y + 1, z, burnt || roll < 0.35 ? "iron_bars" : "gray_stained_glass");
                    if (roll > 0.12) {
                        canvas.set(x, y + 2, z, body + "_carpet");
                    }
                }
            }
        }
    }

    private void barricade(Canvas canvas, Prop prop, LotMap lots) {
        int dx = -SIDES[prop.side][1];
        int dz = SIDES[prop.side][0];
        for (int i = -4; i <= 4; i++) {
            int x = prop.x + dx * i;
            int z = prop.z + dz * i;
            if (lots.roadAt(x, z) == null || i == prop.variant % 5 - 2) {
                continue;
            }
            int y = Math.ceilDiv(site.ground.halves(x, z), 2);
            canvas.set(x, y, z, Math.floorMod(i, 2) == 0 ? "yellow_concrete" : "black_concrete");
            canvas.set(x, y + 1, z, Math.floorMod(i, 3) == 0 ? "dark_oak_fence" : "iron_bars");
            clear(canvas, x, y + 2, z);
        }
    }
}
