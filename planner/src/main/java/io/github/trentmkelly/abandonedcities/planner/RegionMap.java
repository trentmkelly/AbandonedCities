package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.CityMap.Ink;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Style;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

import static io.github.trentmkelly.abandonedcities.planner.CityMap.SIZE;

/** A road map of the whole region: cities by name, the highways between them, towns as dots, land and sea. */
public final class RegionMap {

    /** A city is only named if at least this much of the way to its middle is on the map, in pixels. */
    private static final int EDGE = 4;
    /** Longest line of a name, in pixels. */
    private static final int LINE = 44;
    private static final int LINE_HEIGHT = 6;
    /** Fewer pixels of water than this in one place are left out. */
    private static final int SMALLEST_LAKE = 16;
    private static final int SMALLEST_ISLAND = 7;
    private static final int HIGH = 38;
    private static final int HIGHER = 75;

    private final Planner planner;
    private final Sheet sheet;
    private final int block;
    private final int minX;
    private final int minZ;
    private final List<City> cities;

    private RegionMap(Planner planner, Sheet sheet) {
        this.planner = planner;
        this.sheet = sheet;
        this.block = 1 << sheet.scale();
        this.minX = sheet.centreX() - sheet.width() / 2;
        this.minZ = sheet.centreZ() - sheet.width() / 2;
        int inside = EDGE * block;
        this.cities = planner.citiesIn(minX + inside, minZ + inside, minX + sheet.width() - inside, minZ + sheet.width() - inside);
    }

    /**
     * The sheet for this position. It is wide enough for a few cities, however far apart they are, and lies on a grid, so that
     * everybody around has the same one.
     */
    public static Sheet sheet(Planner planner, double x, double z) {
        int scale = 4;
        while (scale < CityMap.WIDEST && SIZE << scale < planner.citySpacing() * 3.2) {
            scale++;
        }
        int step = (SIZE << scale) / 2;
        return new Sheet(Style.REGION, (int) Math.round(x / step) * step, (int) Math.round(z / step) * step, scale);
    }

    /** Quick, unlike {@link #draw}. */
    public static RegionMap of(Planner planner, Sheet sheet) {
        return new RegionMap(planner, sheet);
    }

    /** Every city that is named on it, from north to south. */
    public List<City> cities() {
        return cities.stream().sorted(Comparator.comparingInt(City::z)).toList();
    }

    public Sheet sheet() {
        return sheet;
    }

    /** The picture itself, row by row from the north-west. Finds the way of highways nobody has seen yet, so it may take a while. */
    public Ink[] draw() {
        Ink[] land = land();
        Plate plate = new Plate(land);
        plate.shores();
        for (Highway highway : planner.highwaysNear(minX, minZ, minX + sheet.width(), minZ + sheet.width())) {
            road(plate, highway.road());
        }
        for (Town town : planner.townsIn(minX, minZ, minX + sheet.width(), minZ + sheet.width())) {
            plate.fill(column(town.x()), row(town.z()), 2, 2, Ink.TOWER);
        }
        List<int[]> taken = new ArrayList<>();
        for (GreatSite site : planner.sitesTouching(minX, minZ, minX + sheet.width(), minZ + sheet.width())) {
            symbol(plate, site, taken);
        }
        for (SunkenCity city : planner.sunkenTouching(minX, minZ, minX + sheet.width(), minZ + sheet.width())) {
            sign(plate, column(city.x()), row(city.z()));
            taken.add(new int[]{column(city.x()) - 4, row(city.z()) - 4, 9, 9});
        }
        // Also those whose middle is beyond the edge
        for (City city : planner.citiesTouching(minX, minZ, minX + sheet.width(), minZ + sheet.width())) {
            int reach = Math.max(2, Math.round((float) city.radius() / block));
            for (int dx = -reach; dx <= reach; dx++) {
                for (int dz = -reach; dz <= reach; dz++) {
                    double distance = Math.hypot(dx, dz);
                    int x = column(city.x()) + dx;
                    int z = row(city.z()) + dz;
                    if (distance <= reach + 0.3 && !Plate.isWet(plate.at(x, z))) {
                        plate.set(x, z, distance > reach - 0.7 ? Ink.TOWER : distance < reach * 0.45 ? Ink.LANDMARK : Ink.HOUSE);
                    }
                }
            }
            taken.add(new int[]{column(city.x()) - reach, row(city.z()) - reach, reach * 2 + 1, reach * 2 + 1});
        }
        int[] compass = plate.emptiest(9, 13, taken);
        taken.add(new int[]{compass[0], compass[1], 9, 13});
        List<Name> names = cities.stream().sorted(Comparator.comparingInt(City::radius).reversed()).map(this::name).toList();
        // The first ones do not know yet where the others will be, so everybody gets to move again
        for (int round = 0; round < 4; round++) {
            for (Name name : names) {
                taken.remove(name.box);
                place(name, plate, taken);
                taken.add(name.box);
            }
        }
        for (Name name : names) {
            for (int i = 0; i < name.lines.size(); i++) {
                String line = name.lines.get(i);
                plate.writeOnLand(line, name.box[0] + (name.box[2] - Lettering.width(line)) / 2, name.box[1] + i * LINE_HEIGHT);
            }
        }
        plate.border();
        plate.compass(compass[0], compass[1]);
        if (planner.realm() == Realm.NETHER) {
            plate.turnToLava();
        }
        return plate.pixels();
    }

    private void symbol(Plate plate, GreatSite site, List<int[]> taken) {
        String[] symbol = symbol(site.kind());
        if (symbol == null) {
            return;
        }
        int last = Integer.MIN_VALUE;
        for (GreatSite.Mast mast : site.masts()) {
            int[] at = site.world(mast.x(), mast.z());
            int pixel = column(at[0]) + row(at[1]) * 2;
            if (Math.abs(pixel - last) >= 2) {
                last = pixel;
                plate.set(column(at[0]), row(at[1]), Ink.TOWER);
            }
        }
        int width = symbol[0].length();
        int x = column(site.x()) - width / 2;
        int z = row(site.z()) - symbol.length / 2;
        for (int i = 0; i < width * symbol.length; i++) {
            if (symbol[i / width].charAt(i % width) == '#') {
                plate.set(x + i % width, z + i / width, Ink.FRAME);
            }
        }
        taken.add(new int[]{x - 1, z - 1, width + 2, symbol.length + 2});
    }

    /** Null for what the people who printed the map did not know about. */
    private static String[] symbol(GreatSite.Kind kind) {
        return switch (kind) {
            case POWER_STATION -> new String[]{"###.###", ".#...#.", ".#...#.", "###.###"};
            case MINE -> new String[]{"##.##", "##.##", "..#..", ".#.#.", "#...#"};
            case OBSERVATORY -> new String[]{"#...#", "#.#.#", ".###.", "..#..", ".###."};
            case LAUNCH_SITE -> new String[]{"..#..", ".###.", ".###.", ".###.", "#.#.#"};
            case PARK -> new String[]{".###.", "#.#.#", "#####", "#.#.#", ".###.", "#...#"};
            case GLASSHOUSES -> new String[]{"..#..", ".#.#.", "#.#.#", "#####"};
            case DRILL -> new String[]{"..#..", "..#..", ".#.#.", ".###.", "#...#"};
            case RESORT -> new String[]{"...#...", "..###..", ".#...#.", "#..#..#"};
            case SEA_PLATFORM -> new String[]{"..#..", ".###.", "#####", "#...#", "#...#"};
            case LABORATORY, WRECKS -> null;
        };
    }

    /** Two rings out at sea, and not a word about them. */
    private static void sign(Plate plate, int x, int z) {
        for (int dx = -4; dx <= 4; dx++) {
            for (int dz = -4; dz <= 4; dz++) {
                double distance = Math.hypot(dx, dz);
                if ((distance < 0.5 || Math.abs(distance - 2) < 0.5 || Math.abs(distance - 4) < 0.45) && Plate.isWet(plate.at(x + dx, z + dz))) {
                    plate.set(x + dx, z + dz, Ink.SHORE);
                }
            }
        }
    }

    private int column(int x) {
        return Math.floorDiv(x - minX, block);
    }

    private int row(int z) {
        return Math.floorDiv(z - minZ, block);
    }

    /** Sea, lowland and two kinds of high ground, each lit from the north-west where it rises. */
    private Ink[] land() {
        double sea = planner.seaLevel();
        Ink[] land = new Ink[SIZE * SIZE];
        for (int i = 0; i < land.length; i++) {
            int x = minX + i % SIZE * block;
            int z = minZ + i / SIZE * block;
            double height = 0;
            int wet = 0;
            // Rivers are narrower than a pixel, so one look is not enough to follow them
            for (int look = 0; look < 4; look++) {
                double here = planner.heightAt(x + block * (look % 2 * 2 + 1) / 4, z + block * (look / 2 * 2 + 1) / 4) - sea;
                height += here / 4;
                wet += here < -1 ? 1 : 0;
            }
            land[i] = wet >= 2 ? Ink.WATER : height > HIGHER ? Ink.MOUNTAIN : height > HIGH ? Ink.HILL : Ink.PAPER;
        }
        Plate.drop(land, true, SMALLEST_LAKE);
        Plate.drop(land, false, SMALLEST_ISLAND);
        return land;
    }

    private void road(Plate plate, Road road) {
        List<Road.Point> points = road.points();
        for (int i = 1; i < points.size(); i++) {
            Road.Point from = points.get(i - 1);
            Road.Point to = points.get(i);
            int steps = Math.max(1, (int) Math.ceil(Road.distance(from, to) / block * 2));
            for (int s = 0; s <= steps; s++) {
                double t = (double) s / steps;
                plate.set(column((int) (from.x() + (to.x() - from.x()) * t)), row((int) (from.z() + (to.z() - from.z()) * t)), Ink.HIGHWAY);
            }
        }
    }

    /** A name on its way to its place, given as x, z, width and height. */
    private static final class Name {

        private final List<String> lines;
        private final int[][] spots;
        private int[] box;

        private Name(List<String> lines, int[][] spots) {
            this.lines = lines;
            this.spots = spots;
            this.box = spots[0];
        }
    }

    private Name name(City city) {
        List<String> lines = lines(city.name().toUpperCase(Locale.ROOT));
        int width = lines.stream().mapToInt(Lettering::width).max().orElseThrow();
        int height = lines.size() * LINE_HEIGHT - 1;
        int reach = Math.max(2, Math.round((float) city.radius() / block)) + 2;
        int x = column(city.x());
        int z = row(city.z());
        int slant = reach * 2 / 3;
        // The best ones first
        int[][] corners = {{x - width / 2, z + reach}, {x - width / 2, z - reach - height}, {x + reach, z - height / 2}, {x - reach - width, z - height / 2},
                {x + slant, z + slant}, {x - slant - width, z + slant}, {x + slant, z - slant - height}, {x - slant - width, z - slant - height}};
        return new Name(lines, Arrays.stream(corners).map(corner -> new int[]{corner[0], corner[1], width, height}).toArray(int[][]::new));
    }

    /** Puts the name beside its city, wherever it hides least. */
    private static void place(Name name, Plate plate, List<int[]> taken) {
        double least = Double.MAX_VALUE;
        for (int i = 0; i < name.spots.length; i++) {
            int[] spot = name.spots[i];
            int[] box = {Math.clamp(spot[0], 3, SIZE - 3 - spot[2]), Math.clamp(spot[1], 3, SIZE - 3 - spot[3]), spot[2], spot[3]};
            double hidden = i + (Math.abs(box[0] - spot[0]) + Math.abs(box[1] - spot[1])) * 2;
            for (int[] other : taken) {
                hidden += Plate.overlap(new int[]{box[0] - 2, box[1] - 1, box[2] + 4, box[3] + 2}, other) * 20;
            }
            for (int x = box[0]; x < box[0] + box[2]; x++) {
                for (int z = box[1]; z < box[1] + box[3]; z++) {
                    hidden += plate.at(x, z) == Ink.HIGHWAY || plate.at(x, z) == Ink.TOWER ? 1 : 0;
                }
            }
            if (hidden < least) {
                least = hidden;
                name.box = box;
            }
        }
    }

    private static List<String> lines(String name) {
        int space = name.lastIndexOf(' ');
        return Lettering.width(name) <= LINE || space < 0 ? List.of(name) : Arrays.asList(name.substring(0, space), name.substring(space + 1));
    }
}
