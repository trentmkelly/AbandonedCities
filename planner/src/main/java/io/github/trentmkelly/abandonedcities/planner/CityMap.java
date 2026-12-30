package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.Street.Kind;
import io.github.trentmkelly.abandonedcities.planner.Street.Vec;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.IntSummaryStatistics;
import java.util.List;
import java.util.Locale;
import java.util.function.ToIntFunction;

/** The street map of a city, as somebody once printed it: what to draw on it, and where everything is. */
public final class CityMap {

    /** Width of a map in pixels, which is also the size of the game's own maps. */
    public static final int SIZE = 128;

    /** How far apart icons are kept, in pixels. They are 8 wide themselves. */
    private static final double ICON_GAP = 7;
    private static final int SEA_MARGIN = 2;
    /** Share of the buildings that may fall off each side of a city's map. */
    private static final int STRAY_PERCENT = 4;
    /** Room for the icon of a station at the edge, in pixels. */
    private static final int STATION_MARGIN = 6;

    public enum Style { CITY, DISTRICT, SUBWAY }

    /** What a pixel shows. The colours are all ones the game's maps have. */
    public enum Ink {
        PAPER(0xd5c98d), FRAME(0x4c3223), LABEL(0xfffcf5), WATER(0x6699d8), SHORE(0x486c98),
        GROUND(0xd1b1a1), PARK(0x6d9930), SQUARE(0xd8af93), HOUSE(0xb4998b), BUILDING(0x937c71),
        TOWER(0x745c55), LANDMARK(0x7a3427), LANE(0xd9d9d3), STREET(0xfffcf5), AVENUE(0xf7e9a3), HIGHWAY(0xd87f33),
        FAINT(0xb4b2ad), RED(0xdc0000), BLUE(0x334cb2), GREEN(0x007c00), AMBER(0xba6e2c),
        LAVA(0xbd3031), LAVA_SHORE(0x852122);

        public final int rgb;

        Ink(int rgb) {
            this.rgb = rgb;
        }
    }

    /**
     * One sheet of the map. All of them can be drawn again from this alone.
     *
     * @param scale  each pixel is 2 to the power of this many blocks wide
     */
    public record Sheet(Style style, int centreX, int centreZ, int scale) {

        public int width() {
            return SIZE << scale;
        }

        public boolean shows(double x, double z) {
            return Math.abs(x - centreX) < width() / 2.0 && Math.abs(z - centreZ) < width() / 2.0;
        }
    }

    /**
     * Something worth finding.
     *
     * @param id  a landmark type, "square", "station" or "interchange"
     */
    public record Place(String id, String name, int x, int z, int minX, int minZ, int maxX, int maxZ) {

        /** Distance to the edge of the plot; 0 for whoever stands on it. */
        public double distanceTo(double fromX, double fromZ) {
            return Math.hypot(Math.max(0, Math.max(minX - fromX, fromX - maxX)),
                    Math.max(0, Math.max(minZ - fromZ, fromZ - maxZ)));
        }

        /** Which of the 8 compass directions it lies in, counting clockwise from north. */
        public int directionFrom(double fromX, double fromZ) {
            return Math.floorMod(Math.round(Math.atan2(x - fromX, fromZ - z) / (Math.PI / 4)), 8);
        }
    }

    private final Planner planner;
    private final CityLayout layout;
    private final CityPlan plan;
    private final City city;
    private final List<Place> landmarks = new ArrayList<>();
    private final List<Place> stations = new ArrayList<>();
    private final Sheet whole;
    private final Sheet network;

    private CityMap(Planner planner, City city) {
        this.planner = planner;
        this.city = city;
        this.layout = planner.layout(city);
        this.plan = layout.plan();
        for (Lot lot : layout.lots().lots()) {
            if (lot.landmark() >= 0) {
                LandmarkType type = plan.landmarks().get(lot.landmark()).type();
                landmarks.add(place(type.id(), type.name(), lot));
            } else if (lot.use() == Lot.Use.PLAZA) {
                landmarks.add(place("square", "Main square", lot));
            }
        }
        for (int i = 0; i < layout.subway().stations().size(); i++) {
            Subway.Station station = layout.subway().stations().get(i);
            stations.add(new Place(layout.subway().isInterchange(i) ? "interchange" : "station", station.name(),
                    station.x(), station.z(), station.x(), station.z(), station.x(), station.z()));
        }
        int[] x = span(Lot::minX, Lot::maxX);
        int[] z = span(Lot::minZ, Lot::maxZ);
        int scale = 2;
        while (scale < 4 && SIZE << scale < Math.max(x[1] - x[0], z[1] - z[0])) {
            scale++;
        }
        this.whole = new Sheet(Style.CITY, (x[0] + x[1]) / 2, (z[0] + z[1]) / 2, scale);
        this.network = network();
    }

    /** The subway goes on the same sheet as the city if every station fits, and otherwise on one of its own. */
    private Sheet network() {
        Sheet same = new Sheet(Style.SUBWAY, whole.centreX(), whole.centreZ(), whole.scale());
        IntSummaryStatistics x = stations.stream().mapToInt(Place::x).summaryStatistics();
        IntSummaryStatistics z = stations.stream().mapToInt(Place::z).summaryStatistics();
        double clear = 1 - 2.0 * STATION_MARGIN / SIZE;
        double reach = same.width() / 2.0 * clear;
        if (stations.stream().allMatch(place -> Math.abs(place.x() - same.centreX()) < reach && Math.abs(place.z() - same.centreZ()) < reach)) {
            return same;
        }
        int scale = whole.scale();
        while (scale < 4 && (SIZE << scale) * clear < Math.max(x.getMax() - x.getMin(), z.getMax() - z.getMin())) {
            scale++;
        }
        return new Sheet(Style.SUBWAY, (x.getMin() + x.getMax()) / 2, (z.getMin() + z.getMax()) / 2, scale);
    }

    /** From where to where most of the city lies. A few far-off gardens should not halve the size of everything. */
    private int[] span(ToIntFunction<Lot> from, ToIntFunction<Lot> to) {
        List<Lot> built = layout.lots().lots().stream().filter(lot -> lot.storeys() > 0).toList();
        if (built.isEmpty()) {
            throw new IllegalStateException(city.name() + " has no buildings");
        }
        int[] starts = built.stream().mapToInt(from).sorted().toArray();
        int[] ends = built.stream().mapToInt(to).sorted().toArray();
        int stray = built.size() * STRAY_PERCENT / 100;
        return new int[]{starts[stray], ends[ends.length - 1 - stray]};
    }

    /** Lays out the city if nobody has been there yet, which takes a while. */
    public static CityMap of(Planner planner, City city) {
        return new CityMap(planner, city);
    }

    private static Place place(String id, String name, Lot lot) {
        return new Place(id, name, (lot.minX() + lot.maxX()) / 2, (lot.minZ() + lot.maxZ()) / 2,
                lot.minX(), lot.minZ(), lot.maxX(), lot.maxZ());
    }

    public City city() {
        return city;
    }

    public List<Place> landmarks() {
        return landmarks;
    }

    public List<Place> stations() {
        return stations;
    }

    public boolean hasSubway() {
        return !stations.isEmpty();
    }

    /** The names of the lines that stop at a station. */
    public List<String> linesAt(Place station) {
        int index = stations.indexOf(station);
        return layout.subway().lines().stream().filter(line -> line.stops().contains(index)).map(Subway.Line::name).toList();
    }

    /** The sheet for somebody at this position. Close-ups change only near their edge, so nobody flips to and fro. */
    public Sheet sheet(Style style, double x, double z, Sheet current) {
        if (style != Style.DISTRICT) {
            return style == Style.CITY ? whole : network;
        }
        int width = SIZE << 1;
        if (current != null && current.style() == style && Math.max(Math.abs(x - current.centreX()),
                Math.abs(z - current.centreZ())) < width * 0.38) {
            return current;
        }
        int step = width / 2;
        // Beyond the outskirts there is nothing to see close up
        double limit = whole.width() / 2.0;
        double atX = Math.max(-limit, Math.min(limit, x - city.x()));
        double atZ = Math.max(-limit, Math.min(limit, z - city.z()));
        return new Sheet(style, city.x() + (int) Math.round(atX / step) * step,
                city.z() + (int) Math.round(atZ / step) * step, 1);
    }

    /** The places marked on a sheet. On the map of the whole city that is all of them, if need be at its edge. */
    public List<Place> placesOn(Sheet sheet) {
        List<Place> places = new ArrayList<>(sheet.style() == Style.SUBWAY ? List.of() : landmarks);
        if (sheet.style() != Style.CITY) {
            places.addAll(stations);
        }
        places.removeIf(place -> sheet.style() == Style.DISTRICT && !sheet.shows(place.x(), place.z()));
        return places;
    }

    /** Where to print the icon of each place, in blocks: on the spot, or beside it where icons would overlap. */
    public List<Vec> iconsOn(Sheet sheet) {
        List<Place> places = placesOn(sheet);
        double[][] at = new double[places.size()][];
        for (int i = 0; i < at.length; i++) {
            at[i] = new double[]{places.get(i).x(), places.get(i).z()};
        }
        double gap = ICON_GAP * (1 << sheet.scale());
        double edge = sheet.width() / 2.0 - gap * 0.6;
        for (int round = 0; round < 60; round++) {
            for (int a = 0; a < at.length; a++) {
                for (int b = a + 1; b < at.length; b++) {
                    double dx = at[b][0] - at[a][0];
                    double dz = at[b][1] - at[a][1];
                    double distance = Math.hypot(dx, dz);
                    if (distance < gap) {
                        double push = (gap - distance) / 2 * 0.6;
                        double ux = distance < 0.01 ? 1 : dx / distance;
                        double uz = distance < 0.01 ? 0 : dz / distance;
                        at[a][0] -= ux * push;
                        at[a][1] -= uz * push;
                        at[b][0] += ux * push;
                        at[b][1] += uz * push;
                    }
                }
                at[a][0] = sheet.centreX() + Math.max(-edge, Math.min(edge, at[a][0] - sheet.centreX()));
                at[a][1] = sheet.centreZ() + Math.max(-edge, Math.min(edge, at[a][1] - sheet.centreZ()));
            }
        }
        return Arrays.stream(at).map(spot -> new Vec(spot[0], spot[1])).toList();
    }

    /** The closest places, nearest first. */
    public static List<Place> nearest(List<Place> places, double x, double z, int count) {
        return places.stream().sorted(Comparator.comparingDouble(place -> place.distanceTo(x, z))).limit(count).toList();
    }

    /** The picture itself, row by row from the north-west. */
    public Ink[] draw(Sheet sheet) {
        return new Drawing(sheet).draw();
    }

    private final class Drawing {

        private final Sheet sheet;
        private final int block;
        private final int minX;
        private final int minZ;
        private final Ink[] pixels = new Ink[SIZE * SIZE];

        Drawing(Sheet sheet) {
            this.sheet = sheet;
            this.block = 1 << sheet.scale();
            this.minX = sheet.centreX() - sheet.width() / 2;
            this.minZ = sheet.centreZ() - sheet.width() / 2;
        }

        Ink[] draw() {
            boolean subway = sheet.style() == Style.SUBWAY;
            for (int i = 0; i < pixels.length; i++) {
                Ink land = land(minX + i % SIZE * block, minZ + i / SIZE * block);
                pixels[i] = subway && land != Ink.PAPER && land != Ink.WATER ? Ink.GROUND : land;
            }
            shores();
            highways(subway ? Ink.FAINT : Ink.HIGHWAY);
            for (Kind kind : Kind.values()) {
                Ink ink = ink(kind);
                boolean minor = kind.ordinal() < (subway || block > 8 ? Kind.AVENUE : block > 4 ? Kind.STREET : Kind.LANE).ordinal();
                if (minor && kind != Kind.CANAL) {
                    continue;
                }
                for (Street street : layout.streets()) {
                    if (street.kind() == kind) {
                        line(street.points(), subway ? 1 : (double) kind.width / block, subway && ink != Ink.WATER ? Ink.FAINT : ink, 0);
                    }
                }
            }
            if (subway) {
                tracks();
            }
            if (sheet.style() != Style.DISTRICT) {
                decorate(subway);
            }
            if (planner.realm() == Realm.NETHER) {
                Arrays.setAll(pixels, i -> pixels[i] == Ink.WATER ? Ink.LAVA : pixels[i] == Ink.SHORE ? Ink.LAVA_SHORE : pixels[i]);
            }
            return pixels;
        }

        /** What fills most of this pixel, leaving out streets: those are drawn on top as clean lines. */
        private Ink land(int fromX, int fromZ) {
            int[] votes = new int[Ink.values().length];
            int step = Math.min(block, LotMap.CELL);
            boolean street = false;
            for (int x = fromX; x < fromX + block; x += step) {
                for (int z = fromZ; z < fromZ + block; z += step) {
                    Lot lot = layout.lots().lotAt(x, z);
                    if (lot != null) {
                        votes[ink(lot, layout.lots().isBuilt(x, z)).ordinal()]++;
                    } else if (layout.lots().roadAt(x, z) != null || layout.lots().isPavement(x, z)) {
                        street = true;
                    } else {
                        votes[(isWater(x, z) ? Ink.WATER : Ink.PAPER).ordinal()]++;
                    }
                }
            }
            int best = 0;
            for (int i = 1; i < votes.length; i++) {
                best = votes[i] > votes[best] ? i : best;
            }
            return votes[best] == 0 && street ? Ink.LANE : Ink.values()[best];
        }

        private boolean isWater(int x, int z) {
            boolean planned = x >= plan.minX() && z >= plan.minZ() && x < plan.minX() + plan.width() && z < plan.minZ() + plan.width();
            // The open country is only known roughly, so a puddle there may not exist
            return planned ? plan.isWater(x, z) : planner.heightAt(x, z) < plan.seaLevel() - SEA_MARGIN;
        }

        private static Ink ink(Lot lot, boolean built) {
            return switch (lot.use()) {
                case LANDMARK -> Ink.LANDMARK;
                case PARK -> Ink.PARK;
                case PLAZA -> Ink.SQUARE;
                default -> !built ? Ink.GROUND : lot.storeys() > 8 ? Ink.TOWER
                        : lot.use() == Lot.Use.HOUSE || lot.use() == Lot.Use.ROW_HOUSE ? Ink.HOUSE : Ink.BUILDING;
            };
        }

        private static Ink ink(Kind kind) {
            return switch (kind) {
                case LANE -> Ink.LANE;
                case STREET -> Ink.STREET;
                case CANAL -> Ink.WATER;
                case AVENUE, GRAND_AVENUE -> Ink.AVENUE;
                case HIGHWAY -> Ink.HIGHWAY;
            };
        }

        private void shores() {
            for (int i = 0; i < pixels.length; i++) {
                int x = i % SIZE;
                int z = i / SIZE;
                if (pixels[i] == Ink.WATER && (isLand(x - 1, z) || isLand(x + 1, z) || isLand(x, z - 1) || isLand(x, z + 1))) {
                    pixels[i] = Ink.SHORE;
                }
            }
        }

        private boolean isLand(int x, int z) {
            return x >= 0 && z >= 0 && x < SIZE && z < SIZE && pixels[x + z * SIZE] != Ink.WATER && pixels[x + z * SIZE] != Ink.SHORE;
        }

        private void highways(Ink ink) {
            for (Highway highway : planner.highwaysNear(minX, minZ, minX + sheet.width(), minZ + sheet.width())) {
                List<Vec> run = new ArrayList<>();
                Road.Point last = null;
                for (Road.Point point : highway.road().points()) {
                    // Tunnels are dashed, so every change between open road and tunnel starts a new line
                    if (last != null && (last.kind() == Road.Kind.TUNNEL) != (point.kind() == Road.Kind.TUNNEL)) {
                        run.add(new Vec(point.x(), point.z()));
                        line(run, (double) Kind.HIGHWAY.width / block, ink, last.kind() == Road.Kind.TUNNEL ? 3 : 0);
                        run.clear();
                    }
                    run.add(new Vec(point.x(), point.z()));
                    last = point;
                }
                line(run, (double) Kind.HIGHWAY.width / block, ink, last != null && last.kind() == Road.Kind.TUNNEL ? 3 : 0);
            }
        }

        private void tracks() {
            for (Subway.Line line : layout.subway().lines()) {
                Ink ink = switch (line.name()) {
                    case "Blue Line" -> Ink.BLUE;
                    case "Green Line", "Envy Line" -> Ink.GREEN;
                    case "Amber Line" -> Ink.AMBER;
                    default -> Ink.RED;
                };
                line(line.track(), 2.3, ink, 0);
            }
        }

        /** @param dash  length of the dashes in pixels, or 0 for an unbroken line */
        private void line(List<Vec> points, double width, Ink ink, int dash) {
            double travelled = 0;
            for (int i = 1; i < points.size(); i++) {
                Vec from = points.get(i - 1);
                Vec to = points.get(i);
                double length = from.distanceTo(to) / block;
                int steps = Math.max(1, (int) Math.ceil(length * 2));
                for (int s = 0; s <= steps; s++) {
                    double t = (double) s / steps;
                    if (dash == 0 || (int) ((travelled + length * t) / dash) % 2 == 0) {
                        dot((from.x() + (to.x() - from.x()) * t - minX) / block, (from.z() + (to.z() - from.z()) * t - minZ) / block, width, ink);
                    }
                }
                travelled += length;
            }
        }

        private void dot(double x, double z, double width, Ink ink) {
            if (width < 1.5) {
                trace((int) Math.floor(x), (int) Math.floor(z), ink);
                return;
            }
            double reach = width / 2;
            for (int px = (int) Math.floor(x - reach); px <= x + reach; px++) {
                for (int pz = (int) Math.floor(z - reach); pz <= z + reach; pz++) {
                    if (Math.hypot(px + 0.5 - x, pz + 0.5 - z) <= reach) {
                        trace(px, pz, ink);
                    }
                }
            }
        }

        /** Streets go around the main square, though their centre lines meet in the middle of it. */
        private void trace(int x, int z, Ink ink) {
            if (x >= 0 && z >= 0 && x < SIZE && z < SIZE && pixels[x + z * SIZE] != Ink.SQUARE) {
                pixels[x + z * SIZE] = ink;
            }
        }

        private void set(int x, int z, Ink ink) {
            if (x >= 0 && z >= 0 && x < SIZE && z < SIZE) {
                pixels[x + z * SIZE] = ink;
            }
        }

        /** A border, and the city's name and a compass wherever they hide least. */
        private void decorate(boolean subway) {
            String name = city.name().toUpperCase(Locale.ROOT);
            int width = Math.max(Lettering.width(name), subway ? Lettering.width("SUBWAY") : 0) + 6;
            int height = subway ? 17 : 11;
            int[] title = emptiest(width, height, null);
            int[] compass = emptiest(9, 13, new int[]{title[0], title[1], width, height});
            for (int i = 0; i < SIZE; i++) {
                set(i, 0, Ink.TOWER);
                set(i, SIZE - 1, Ink.TOWER);
                set(0, i, Ink.TOWER);
                set(SIZE - 1, i, Ink.TOWER);
            }
            box(title[0], title[1], width, height);
            write(name, title[0] + (width - Lettering.width(name)) / 2, title[1] + 3);
            if (subway) {
                write("SUBWAY", title[0] + (width - Lettering.width("SUBWAY")) / 2, title[1] + 9);
            }
            String[] arrow = {"....#....", "...###...", "..#####..", ".#######.", "....#....", "....#...."};
            for (int row = 0; row < arrow.length; row++) {
                for (int column = 0; column < arrow[row].length(); column++) {
                    if (arrow[row].charAt(column) == '#') {
                        set(compass[0] + column, compass[1] + 6 + row, Ink.FRAME);
                    }
                }
            }
            write("N", compass[0] + 2, compass[1]);
        }

        private int[] emptiest(int width, int height, int[] taken) {
            List<Vec> icons = iconsOn(sheet);
            int far = SIZE - 3;
            int[][] spots = {{3, 3}, {far - width, 3}, {3, far - height}, {far - width, far - height},
                    {(SIZE - width) / 2, 3}, {(SIZE - width) / 2, far - height}};
            int[] best = null;
            int least = Integer.MAX_VALUE;
            for (int[] spot : spots) {
                if (taken != null && spot[0] < taken[0] + taken[2] + 2 && taken[0] < spot[0] + width + 2
                        && spot[1] < taken[1] + taken[3] + 2 && taken[1] < spot[1] + height + 2) {
                    continue;
                }
                int hidden = 0;
                for (Vec icon : icons) {
                    double x = (icon.x() - minX) / block;
                    double z = (icon.z() - minZ) / block;
                    hidden += x > spot[0] - 4 && x < spot[0] + width + 4 && z > spot[1] - 4 && z < spot[1] + height + 4 ? 1000 : 0;
                }
                for (int x = spot[0]; x < spot[0] + width; x++) {
                    for (int z = spot[1]; z < spot[1] + height; z++) {
                        Ink ink = pixels[x + z * SIZE];
                        hidden += ink == Ink.PAPER ? 0 : ink == Ink.WATER ? 1 : 4;
                    }
                }
                if (hidden < least) {
                    least = hidden;
                    best = spot;
                }
            }
            return best;
        }

        private void box(int x, int z, int width, int height) {
            for (int dx = 0; dx < width; dx++) {
                for (int dz = 0; dz < height; dz++) {
                    boolean edge = dx == 0 || dz == 0 || dx == width - 1 || dz == height - 1;
                    set(x + dx, z + dz, edge ? Ink.FRAME : Ink.LABEL);
                }
            }
        }

        private void write(String text, int x, int z) {
            int at = x;
            for (char letter : text.toCharArray()) {
                String[] rows = Lettering.rows(letter);
                for (int row = 0; row < rows.length; row++) {
                    for (int column = 0; column < rows[row].length(); column++) {
                        if (rows[row].charAt(column) == '#') {
                            set(at + column, z + row, Ink.FRAME);
                        }
                    }
                }
                at += rows[0].length() + 1;
            }
        }
    }
}
