package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityPlan;
import io.github.trentmkelly.abandonedcities.planner.Highway;
import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Town;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/** What stands beside and on one road through open country: signs, billboards, telegraph poles and wrecks. */
final class Roadside {

    /** Where along the road something is, seen by somebody who travels it. */
    record Spot(double x, double z, double y, double dirX, double dirZ, boolean open) {
    }

    /** What the road tells about itself. */
    interface Way {
        double length();

        /** @param forward  false for whoever travels towards the start */
        Spot at(double along, boolean forward);

        /** True where somebody has cleared the road for their own ends. */
        boolean isHeld(double along, boolean forward);
    }

    private interface Prop {
        void build(Canvas canvas, List<Site> cities);
    }

    /** How far from the edge of the road anything can stand. */
    static final int WIDTH = 18;
    private static final int REACH = 9;
    private static final int POLES = 34;
    /** Least distance between two boards, so that none hides another. */
    private static final int APART = 45;
    /** No pole stands this close in front of one. */
    private static final int CLEAR = 22;
    private static final int RED = 0xb01a12;
    private static final int WHITE = 0xffffff;
    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
    private static final String[] PAINT = {"white", "light_gray", "gray", "black", "red", "blue", "yellow", "green", "brown", "orange"};

    private final long seed;
    private final Planner planner;
    private final int sea;
    private final Way way;
    private final double half;
    /** See {@link Mood}. */
    private final int damage;
    private final Rand rand;
    /** Where boards already stand, for travellers in either direction. */
    private final List<Double> boardsAhead = new ArrayList<>();
    private final List<Double> boardsBack = new ArrayList<>();
    private final Map<Long, List<Prop>> byChunk = new HashMap<>();

    private Roadside(long seed, Planner planner, int sea, Way way, double half, int damage) {
        this.seed = seed;
        this.planner = planner;
        this.sea = sea;
        this.way = way;
        this.half = half;
        this.damage = damage;
        Spot start = way.at(0, true);
        this.rand = Rand.at(seed, "roadside", (int) start.x, (int) start.z);
    }

    static Roadside highway(long seed, Planner planner, int sea, Highway highway, Way way, double half, Map<Town, Double> exits, int damage) {
        Roadside side = new Roadside(seed, planner, sea, way, half, damage);
        side.wrecks(38);
        for (boolean forward : new boolean[]{true, false}) {
            City ahead = forward ? highway.to() : highway.from();
            side.welcome(ahead, way.length() - 14, forward);
            exits.forEach((town, along) -> side.exit(town, forward ? along : way.length() - along, forward));
            side.distances(ahead, exits, forward);
            side.billboards(ahead, exits, forward);
        }
        side.poles();
        return side;
    }

    static Roadside country(long seed, Planner planner, int sea, Town town, Way way, double half, int damage) {
        Roadside side = new Roadside(seed, planner, sea, way, half, damage);
        side.wrecks(60);
        // The road was drawn from the town outwards
        side.welcome(town.place(), way.length() - 9, false);
        side.poles();
        return side;
    }

    void build(Canvas canvas, List<Site> cities) {
        byChunk.getOrDefault(key(canvas.minX() >> 4, canvas.minZ() >> 4), List.of()).forEach(prop -> prop.build(canvas, cities));
    }

    private void add(double x, double z, Prop prop) {
        for (int cx = (int) Math.floor(x) - REACH >> 4; cx <= (int) Math.floor(x) + REACH >> 4; cx++) {
            for (int cz = (int) Math.floor(z) - REACH >> 4; cz <= (int) Math.floor(z) + REACH >> 4; cz++) {
                byChunk.computeIfAbsent(key(cx, cz), k -> new ArrayList<>()).add(prop);
            }
        }
    }

    private static long key(int cx, int cz) {
        return ((long) cx << 32) ^ (cz & 0xffffffffL);
    }

    // ---- What there is, and where

    private void wrecks(double spacing) {
        for (double at = rand.between(10, spacing * 2); at < way.length() - 8; ) {
            Spot spot = way.at(at, rand.chance(0.5));
            double lane = rand.between(1.4, Math.max(1.5, half - 2));
            int x = (int) Math.floor(spot.x - spot.dirZ * lane);
            int z = (int) Math.floor(spot.z + spot.dirX * lane);
            int variant = rand.nextInt(1000);
            int facing = side(spot.dirX, spot.dirZ);
            boolean kept = variant % 4 <= damage;
            if (kept && !way.isHeld(at, true) && !way.isHeld(at, false)) {
                add(x, z, (canvas, cities) -> StreetProps.wreck(canvas, x, z, facing, variant, (int) Math.ceil(spot.y), PAINT,
                        damage <= Mood.DESERTED, variant % 6 < Mood.at(damage, 0, 0, 1, 1, 2, 4, 6), this::roll));
            }
            // They pile up in front of the cities, where everybody got stuck at once
            double toCity = Math.min(at, way.length() - at);
            at += rand.between(0.5, 1.9) * spacing * (0.35 + Math.min(4, toCity / 260));
        }
    }

    private void poles() {
        double hand = rand.chance(0.5) ? 1 : -1;
        for (double at = 20; at < way.length() - 20; at += POLES) {
            Spot spot = way.at(at, true);
            double along = hand > 0 ? at : way.length() - at;
            boolean hides = (hand > 0 ? boardsAhead : boardsBack).stream().anyMatch(board -> along > board - CLEAR && along < board + 3);
            int x = offEdge((int) Math.floor(spot.x - spot.dirZ * hand * (half + 4.5)));
            int z = offEdge((int) Math.floor(spot.z + spot.dirX * hand * (half + 4.5)));
            boolean across = Math.abs(spot.dirX) > Math.abs(spot.dirZ);
            boolean broken = damage > Mood.WHOLE && rand.chance(Mood.at(damage, 0, 0.05, 0.12, 0.22, 0.4, 0.65, 0.9));
            int height = 8 - (broken ? rand.nextInt(5) + 1 : 0);
            if (hides || !isDry(x, z) || !spot.open) {
                continue;
            }
            add(x, z, (canvas, cities) -> {
                if (isTaken(cities, x, z) || !isInside(canvas, x, z)) {
                    return;
                }
                int ground = canvas.surface(x, z);
                for (int y = ground; y < ground + height; y++) {
                    canvas.set(x, y, z, "stripped_spruce_log");
                }
                if (!broken) {
                    for (int i = -1; i <= 1; i++) {
                        canvas.set(x + (across ? 0 : i), ground + height - 1, z + (across ? i : 0), i == 0 ? "stripped_spruce_log" : "spruce_fence");
                    }
                }
            });
        }
    }

    /** The edge of a chunk would cut off the crossbar. */
    private static int offEdge(int at) {
        int inside = Math.floorMod(at, 16);
        return at + (inside == 0 ? 1 : inside == 15 ? -1 : 0);
    }

    private void welcome(City place, double along, boolean forward) {
        String people = String.format(Locale.ROOT, "%,d", people(place));
        String text = pick(SignTexts.ALL.welcome()).replace("{name}", place.name()).replace("{people}", people);
        String painted = SignTexts.ALL.farewell().get(place.identity().ending().id());
        board(along, forward, 9, 4, 2, place.isTown() ? "white" : "blue", place.isTown() ? 0x22252b : 0xf2f2ea, text, damage == Mood.WHOLE ? null : painted);
    }

    /** Homes have shrunk to fit the game, so this counts more people than ever fitted into them. */
    private static int people(City place) {
        double area = Math.PI * place.radius() * place.radius();
        int people = (int) (area * (place.isTown() ? 0.05 : 0.34));
        return people - people % (place.isTown() ? 1 : 1000) + (place.isTown() ? 0 : Math.floorMod(place.x() * 31 + place.z(), 1000));
    }

    private void exit(Town town, double along, boolean forward) {
        Spot spot = way.at(along, forward);
        double turn = spot.dirX * (town.z() - spot.z) - spot.dirZ * (town.x() - spot.x);
        String name = town.name();
        board(along - 38, forward, 8, 3, 3, "blue", 0xf2f2ea, turn > 0 ? name + " →" : "← " + name, null);
    }

    private void distances(City ahead, Map<Town, Double> exits, boolean forward) {
        for (double at = 90; at < way.length() - 160; at += rand.between(620, 820)) {
            StringBuilder text = new StringBuilder();
            double here = at;
            exits.entrySet().stream().map(exit -> Map.entry(exit.getKey(), (forward ? exit.getValue() : way.length() - exit.getValue()) - here))
                    .filter(exit -> exit.getValue() > 60).min(Map.Entry.comparingByValue())
                    .ifPresent(exit -> text.append(exit.getKey().name()).append("  ").append(tens(exit.getValue())).append('\n'));
            text.append(ahead.name()).append("  ").append(tens(way.length() - at));
            board(at, forward, 9, 4, 3, "blue", 0xf2f2ea, text.toString(), null);
        }
    }

    private static int tens(double distance) {
        return (int) Math.round(distance / 10) * 10;
    }

    private void billboards(City ahead, Map<Town, Double> exits, boolean forward) {
        List<CityPlan.Landmark> sights = planner.plan(ahead).landmarks();
        for (double at = rand.between(200, 420); at < way.length() - 120; ) {
            double here = at;
            Town town = exits.entrySet().stream().filter(exit -> (forward ? exit.getValue() : way.length() - exit.getValue()) > here + 60)
                    .min(Map.Entry.comparingByValue()).map(Map.Entry::getKey).orElse(null);
            List<CityPlan.Landmark> attractions = town != null && rand.chance(0.5) ? planner.plan(town).landmarks() : sights;
            List<String> choices = attractions.isEmpty() ? null : SignTexts.ALL.adverts().get(attractions.get(rand.nextInt(attractions.size())).type().id());
            boolean local = attractions != sights && choices != null;
            String text = fill(pick(choices == null ? SignTexts.ALL.any() : choices), local ? town.name() : ahead.name(), town, ahead, way.length() - at);
            String painted = rand.chance(0.45) ? fill(pick(SignTexts.ALL.graffiti()), ahead.name(), town, ahead, way.length() - at) : null;
            String[] colours = {"white", "yellow", "light_blue", "red", "orange", "cyan"};
            String colour = colours[rand.nextInt(colours.length)];
            boolean dark = colour.equals("red") || colour.equals("cyan");
            boolean fits = board(at, forward, 13, 6, 5, colour, dark ? 0xfaf5e6 : 0x22252b, text, damage == Mood.WHOLE ? null : painted);
            at += fits ? rand.between(260, 520) : rand.between(40, 90);
        }
    }

    private static String fill(String text, String name, Town town, City ahead, double distance) {
        return text.replace("{city}", name).replace("{town}", name).replace("{near}", town == null ? ahead.name() : town.name())
                .replace("{distance}", Integer.toString(tens(distance)));
    }

    private String pick(List<String> texts) {
        return texts.get(rand.nextInt(texts.size()));
    }

    // ---- How it is built

    /**
     * A board on posts on the right-hand side, square to the world and facing whoever comes along.
     *
     * @param raise    how high its lower edge is above the road
     * @param painted  what somebody wrote over it later, or null
     * @return false if there is no room for it
     */
    private boolean board(double along, boolean forward, int width, int height, int raise, String colour, int ink, String text, String painted) {
        // The dice are thrown first, so that a board that does not fit changes nothing for the others
        int lean = rand.nextInt(1000);
        if (along < 0 || along > way.length()) {
            return false;
        }
        Spot spot = way.at(along, forward);
        int facing = side(-spot.dirX, -spot.dirZ);
        boolean alongX = SIDES[facing][0] == 0;
        double away = half + 2.5 + width / 2.0;
        int x = (int) Math.floor(spot.x - spot.dirZ * away);
        int z = (int) Math.floor(spot.z + spot.dirX * away);
        int bottom = (int) Math.ceil(spot.y) + raise;
        double land = planner.heightAt(x, z);
        if (!spot.open || !isDry(x, z) || land > bottom + 1 || land < bottom - 16) {
            return false;
        }
        List<Double> others = forward ? boardsAhead : boardsBack;
        if (others.stream().anyMatch(other -> Math.abs(other - along) < APART)) {
            return false;
        }
        others.add(along);
        int left = -(width / 2);
        // A wreck of a board says nothing any more
        boolean fallen = lean < Mood.at(damage, 0, 40, 75, 110, 300, 600, 900);
        add(x, z, (canvas, cities) -> {
            if (isTaken(cities, x, z)) {
                return;
            }
            clearView(canvas, cities, x, z, facing, width);
            for (int i = left; i < left + width; i++) {
                int px = x + (alongX ? i : 0);
                int pz = z + (alongX ? 0 : i);
                if (!isInside(canvas, px, pz)) {
                    continue;
                }
                boolean post = i == left + 1 || i == left + width - 2;
                for (int y = bottom - 1; post && y > bottom - 24 && !canvas.isSolid(px, y, pz); y--) {
                    canvas.set(px, y, pz, width > 9 ? "stripped_spruce_log" : "iron_bars");
                }
                // Hills give way to the view of it
                for (int y = bottom; y < Math.max(canvas.surface(px, pz) + 1, bottom + height); y++) {
                    boolean frame = width > 9 && (y == bottom || y == bottom + height - 1 || i == left || i == left + width - 1);
                    boolean gone = y >= bottom + height || fallen && roll(px, y, pz) < 0.7;
                    canvas.set(px, y, pz, gone ? Decay.AIR : frame ? "stripped_spruce_log" : roll(px, y, pz) < Mood.at(damage, 0, 0.02, 0.04, 0.07, 0.12, 0.2, 0.3) ? "light_gray_concrete" : colour + "_concrete");
                }
            }
            if (!fallen && isInside(canvas, x, z)) {
                double cx = x + 0.5 + SIDES[facing][0] * 0.52 + (alongX ? (width % 2 == 0 ? -0.5 : 0) : 0);
                double cz = z + 0.5 + SIDES[facing][1] * 0.52 + (alongX ? 0 : width % 2 == 0 ? -0.5 : 0);
                double inner = width - (width > 9 ? 2.6 : 0.8);
                double tall = height - (width > 9 ? 2.4 : 0.6);
                // Whoever came with a brush used the space that was left at the bottom
                write(canvas, cx, bottom + height / 2.0 + (painted == null ? 0 : tall * 0.2), cz, facing, inner, painted == null ? tall : tall * 0.6, ink, text);
                if (painted != null) {
                    write(canvas, cx, bottom + height / 2.0 - tall * 0.33, cz, facing, inner, tall * 0.34, colour.equals("red") || colour.equals("orange") ? WHITE : RED, painted);
                }
            }
        });
        return true;
    }

    /** Gravel in front of a board, on which no trees grow. */
    private void clearView(Canvas canvas, List<Site> cities, int x, int z, int facing, int width) {
        for (int px = canvas.minX(); px < canvas.minX() + 16; px++) {
            for (int pz = canvas.minZ(); pz < canvas.minZ() + 16; pz++) {
                int ahead = (px - x) * SIDES[facing][0] + (pz - z) * SIDES[facing][1];
                int beside = Math.abs(SIDES[facing][0] == 0 ? px - x : pz - z);
                if (ahead < -1 || ahead > REACH || beside > width / 2 + 1 || isTaken(cities, px, pz)) {
                    continue;
                }
                int ground = canvas.surface(px, pz) - 1;
                String top = canvas.topBlock(px, pz);
                if (canvas.isSolid(px, ground, pz) && !canvas.isSolid(px, ground + 1, pz) && (top.equals("grass_block") || top.equals("podzol"))) {
                    canvas.set(px, ground, pz, roll(px, 11, pz) < 0.8 ? "gravel" : "packed_mud");
                }
            }
        }
    }

    /** As large as fits into the given width and height, around the given middle. */
    private static void write(Canvas canvas, double x, double y, double z, int facing, double width, double height, int ink, String text) {
        double scale = 0;
        List<String> lines = List.of();
        // Breaking long lines leaves room for larger letters
        for (int most = 6; most <= 48; most++) {
            List<String> tried = wrap(text, most);
            int longest = tried.stream().mapToInt(String::length).max().orElse(1);
            // Letters are about 6 pixels wide and lines 10 high, with 40 pixels to a block
            double fits = Math.min(width / (Math.max(1, longest) * 0.15), height / (tried.size() * 0.25));
            if (fits > scale) {
                scale = fits;
                lines = tried;
            }
        }
        canvas.text(x, y - lines.size() * 0.125 * scale, z, facing, scale, ink, String.join("\n", lines));
    }

    /** Breaks lines between words where they get longer than this. */
    static List<String> wrap(String text, int most) {
        List<String> lines = new ArrayList<>();
        for (String line : text.split("\n")) {
            StringBuilder current = new StringBuilder();
            // Two spaces belong between a name and its distance, which stay together
            for (String word : line.split("(?<! ) (?! )")) {
                if (!current.isEmpty() && current.length() + 1 + word.length() > most) {
                    lines.add(current.toString());
                    current.setLength(0);
                }
                current.append(current.isEmpty() ? "" : " ").append(word);
            }
            lines.add(current.toString());
        }
        return lines;
    }

    private static boolean isInside(Canvas canvas, int x, int z) {
        return x >> 4 == canvas.minX() >> 4 && z >> 4 == canvas.minZ() >> 4;
    }

    /** True where a city or town has something of its own. */
    private static boolean isTaken(List<Site> cities, int x, int z) {
        for (Site city : cities) {
            LotMap lots = city.layout.lots();
            if (lots.lotAt(x, z) != null || lots.roadAt(x, z) != null || lots.isPavement(x, z)) {
                return true;
            }
        }
        return false;
    }

    private boolean isDry(int x, int z) {
        return planner.heightAt(x, z) >= sea + 1;
    }

    private static int side(double dx, double dz) {
        return Math.abs(dx) > Math.abs(dz) ? dx > 0 ? 1 : 3 : dz > 0 ? 2 : 0;
    }

    private double roll(int x, int y, int z) {
        return Rand.roll(seed, x, y, z);
    }
}
