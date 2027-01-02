package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.builder.Rails.Rail;
import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.Street.Vec;
import io.github.trentmkelly.abandonedcities.planner.Subway;
import io.github.trentmkelly.abandonedcities.planner.Subway.Line;
import io.github.trentmkelly.abandonedcities.planner.Subway.Station;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import static io.github.trentmkelly.abandonedcities.builder.Decay.AIR;

/**
 * Tunnels, stations and the stairs down to them. Tunnels are described by distance across and along the track, so
 * stations work at any angle. Each line runs at its own depth, so lines can cross anywhere.
 */
final class SubwayBuilder {

    private static final int FIRST_DEPTH = 15;
    private static final int LINE_DEPTH = 9;
    /** Above the bedrock of the Nether. */
    private static final int LOWEST = 6;
    private static final int HALL_LENGTH = 24;
    private static final double HALL_WIDTH = 8.5;
    private static final double TUNNEL_WIDTH = 4;
    /** Half the width of the track bed between two platforms. */
    private static final double BED_WIDTH = 3.6;
    static final int SHAFT = 3;

    /** @param level  y of the track bed's surface at each point */
    private record Track(Line line, double[] level, double[] fromStation) {
    }

    /**
     * Stairs winding down around a pillar.
     *
     * @param landings  where each connecting passage leads: x, z, y of the platform, and which line
     */
    private record Shaft(Station station, int x, int z, int top, int bottom, List<int[]> landings) {
    }

    private final Site site;
    private final Lines<Track> tracks = new Lines<>(20);
    private final List<Shaft> shafts = new ArrayList<>();
    private final List<List<Rail>> loops = new ArrayList<>();
    private final Map<Long, List<Rail>> railsByChunk = new HashMap<>();

    SubwayBuilder(Site site) {
        this.site = site;
        Subway subway = site.layout.subway();
        List<List<int[]>> landings = new ArrayList<>();
        subway.stations().forEach(s -> landings.add(new ArrayList<>()));
        for (int n = 0; n < subway.lines().size(); n++) {
            Line line = subway.lines().get(n);
            Track track = lay(line, FIRST_DEPTH + n * LINE_DEPTH);
            double along = 0;
            for (int i = 1; i < line.track().size(); i++) {
                Vec a = line.track().get(i - 1);
                Vec b = line.track().get(i);
                Lines.Segment<Track> segment = new Lines.Segment<>(track, i, a.x(), a.z(), b.x(), b.z(), along);
                tracks.add(segment);
                along += segment.length();
            }
            List<Rail> loop = Rails.loop(line.track(), (x, z) -> bed(nearest(line, x, z)), this::isWet);
            loops.add(loop);
            for (Rail rail : loop) {
                railsByChunk.computeIfAbsent(chunk(rail.x() >> 4, rail.z() >> 4), key -> new ArrayList<>()).add(rail);
            }
            for (int stop : line.stops()) {
                Station station = subway.stations().get(stop);
                int best = 0;
                for (int i = 0; i < line.track().size(); i++) {
                    if (distance(line.track().get(i), station) < distance(line.track().get(best), station)) {
                        best = i;
                    }
                }
                landings.get(stop).add(new int[]{station.x(), station.z(), (int) Math.round(track.level[best]) + 1, n});
            }
        }
        for (int i = 0; i < subway.stations().size(); i++) {
            Shaft shaft = landings.get(i).isEmpty() ? null : sink(subway.stations().get(i), landings.get(i));
            if (shaft != null) {
                shafts.add(shaft);
            }
        }
    }

    private static long chunk(int cx, int cz) {
        return ((long) cx << 32) ^ (cz & 0xffffffffL);
    }

    /** Each line's rails, in the order a cart passes them. */
    List<List<Rail>> loops() {
        return loops;
    }

    private Lines.Hit<Track> nearest(Line line, int x, int z) {
        Lines.Hit<Track> hit = null;
        for (Lines.Segment<Track> segment : tracks.near(x + 0.5, z + 0.5)) {
            if (segment.owner().line == line) {
                Lines.Hit<Track> next = Lines.hit(segment, x + 0.5, z + 0.5);
                hit = hit == null || Math.abs(next.across()) < Math.abs(hit.across()) ? next : hit;
            }
        }
        return hit;
    }

    /** Height just above the track bed. */
    private static int bed(Lines.Hit<Track> hit) {
        double[] level = hit.segment().owner().level;
        int i = hit.segment().index();
        return (int) Math.round(level[i - 1] + (level[i] - level[i - 1]) * hit.t());
    }

    private static double distance(Vec a, Station b) {
        return Math.hypot(a.x() - b.x(), a.z() - b.z());
    }

    /** Keeps the track a set depth under the streets, smoothed so that trains could have climbed it. */
    private Track lay(Line line, int depth) {
        int n = line.track().size();
        double[] level = new double[n];
        double[] fromStation = new double[n];
        for (int i = 0; i < n; i++) {
            Vec p = line.track().get(i);
            level[i] = Math.min(site.ground.level(p.x(), p.z()), site.layout.plan().heightAt(p.x(), p.z())) - depth;
            if (site.layout.cavern() != null) {
                // Bedrock is not far away, and a second line has to fit in between
                level[i] = Math.max(level[i], depth == FIRST_DEPTH ? LOWEST + LINE_DEPTH : LOWEST);
            }
            // Stay well below any earlier line that is close, wherever the land made that one dip
            for (Lines.Segment<Track> other : tracks.near(p.x(), p.z())) {
                level[i] = Math.min(level[i], Math.min(other.owner().level[other.index() - 1], other.owner().level[other.index()]) - LINE_DEPTH);
            }
            fromStation[i] = Double.MAX_VALUE;
            for (int stop : line.stops()) {
                fromStation[i] = Math.min(fromStation[i], distance(p, site.layout.subway().stations().get(stop)));
            }
        }
        for (int pass = 0; pass < 2; pass++) {
            for (int i = 1; i < n; i++) {
                level[i] = Math.min(level[i], level[i - 1] + 1.2);
            }
            for (int i = n - 2; i >= 0; i--) {
                level[i] = Math.min(level[i], level[i + 1] + 1.2);
            }
        }
        // Platforms are flat
        for (int stop : line.stops()) {
            Station station = site.layout.subway().stations().get(stop);
            double lowest = Double.MAX_VALUE;
            for (int i = 0; i < n; i++) {
                if (distance(line.track().get(i), station) < HALL_LENGTH + 12) {
                    lowest = Math.min(lowest, level[i]);
                }
            }
            for (int i = 0; i < n; i++) {
                if (distance(line.track().get(i), station) < HALL_LENGTH + 12) {
                    level[i] = lowest;
                }
            }
        }
        return new Track(line, level, fromStation);
    }

    /** Finds a spot beside the road for the entrance. */
    private Shaft sink(Station station, List<int[]> landings) {
        LotMap lots = site.layout.lots();
        int[] best = null;
        double bestScore = Double.MAX_VALUE;
        for (int dx = -26; dx <= 26; dx++) {
            for (int dz = -26; dz <= 26; dz++) {
                int x = station.x() + dx;
                int z = station.z() + dz;
                double score = Math.abs(Math.hypot(dx, dz) - HALL_WIDTH - 5.5);
                for (int cx = -SHAFT; cx <= SHAFT; cx += 2) {
                    for (int cz = -SHAFT; cz <= SHAFT; cz += 2) {
                        score += lots.isBuilt(x + cx, z + cz) ? 40 : lots.roadAt(x + cx, z + cz) != null ? 4 : 0;
                    }
                }
                // The way in is from the north
                for (int cx = -SHAFT; cx <= SHAFT; cx++) {
                    score += lots.isBuilt(x + cx, z - SHAFT - 1) || lots.isBuilt(x + cx, z - SHAFT - 2) ? 15 : 0;
                }
                score += lots.isReserved(x, z) ? 60 : 0;
                // Trains need the space more than the stairs do
                Lines.Hit<Track> track = tracks.nearest(x + 0.5, z + 0.5);
                score += track != null && Math.abs(track.across()) < BED_WIDTH + SHAFT * 1.5 ? 1000
                        : track != null ? Math.max(0, HALL_WIDTH + SHAFT + 5 - Math.abs(track.across())) * 25 : 0;
                if (score < bestScore && !site.layout.plan().isWater(x, z)) {
                    bestScore = score;
                    best = new int[]{x, z};
                }
            }
        }
        if (best == null) {
            return null;
        }
        int bottom = landings.stream().mapToInt(l -> l[2]).min().orElseThrow();
        int top = Math.ceilDiv(site.ground.halves(best[0], best[1]) + 1, 2);
        return new Shaft(station, best[0], best[1], top, bottom, landings);
    }

    /** Heights of this station's platforms, one for each line that stops there. */
    List<int[]> platforms(Station station) {
        return shafts.stream().filter(shaft -> shaft.station.equals(station)).flatMap(shaft -> shaft.landings.stream()).toList();
    }

    /** The stairs of this station: x, z, and the heights of their top and of their lowest floor. Null if there was no room for any. */
    int[] shaft(Station station) {
        return shafts.stream().filter(shaft -> shaft.station.equals(station)).map(shaft -> new int[]{shaft.x, shaft.z, shaft.top, shaft.bottom}).findFirst().orElse(null);
    }

    /** Height of the lowest rails of any line. */
    int lowest() {
        return loops.stream().flatMap(List::stream).mapToInt(Rail::y).min().orElse(0);
    }

    /** True if an entrance takes up this spot, so that nothing else should be built there. */
    boolean isEntrance(int x, int z) {
        for (Shaft shaft : shafts) {
            if (Math.abs(x - shaft.x) <= SHAFT && Math.abs(z - shaft.z) <= SHAFT) {
                return true;
            }
        }
        return false;
    }

    void build(Canvas canvas) {
        for (int x = canvas.minX(); x < canvas.minX() + 16; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                for (Line line : site.layout.subway().lines()) {
                    tunnel(canvas, x, z, line);
                }
            }
        }
        for (Shaft shaft : shafts) {
            if (Math.abs(shaft.x - canvas.minX() - 8) < 48 && Math.abs(shaft.z - canvas.minZ() - 8) < 48) {
                passages(canvas, shaft);
                stairs(canvas, shaft);
            }
        }
        // Last, so that nothing can break the line
        for (Rail rail : railsByChunk.getOrDefault(chunk(canvas.minX() >> 4, canvas.minZ() >> 4), List.of())) {
            rail(canvas, rail);
        }
    }

    private void rail(Canvas canvas, Rail rail) {
        int x = rail.x();
        int y = rail.y();
        int z = rail.z();
        // Gravel needs something to rest on, since there may be a cave below
        canvas.set(x, y - 2, z, "cobblestone");
        canvas.set(x, y - 1, z, rail.type() == Rails.Type.POWERED ? "redstone_block" : site.decay.roll(x, y, z) < 0.6 ? "gravel" : "coarse_dirt");
        canvas.set(x, y, z, rail.block(isWet(y)));
        for (int above = y + 1; above <= y + 2; above++) {
            canvas.set(x, above, z, above < site.seaLevel() && flooded(y, above) ? "water" : AIR);
        }
    }

    private void tunnel(Canvas canvas, int x, int z, Line line) {
        Lines.Hit<Track> hit = nearest(line, x, z);
        if (hit == null || Math.abs(hit.across()) > HALL_WIDTH + 1) {
            return;
        }
        int i = hit.segment().index();
        int level = bed(hit);
        boolean hall = isHall(hit);
        double across = Math.abs(hit.across());
        double width = hall ? HALL_WIDTH : TUNNEL_WIDTH;
        if (across > width + 1) {
            return;
        }
        int height = hall ? 7 : 5;
        String wall = hall ? "white_concrete" : "stone_bricks";
        Decay decay = site.decay;
        if (across > width) {
            for (int y = level - 1; y <= level + height; y++) {
                boolean stripe = hall && y == level + 3;
                canvas.set(x, y, z, stripe ? colour(line) + "_concrete" : decay.wear(wall, x, y, z));
            }
            return;
        }
        int along = (int) Math.floor(hit.along());
        canvas.set(x, level - 1, z, hall && across > BED_WIDTH ? "smooth_stone" : decay.roll(x, level, z) < 0.6 ? "gravel" : "coarse_dirt");
        for (int y = level; y < level + height; y++) {
            // A rounded roof
            boolean arch = y == level + height - 1 && across > width - 1.2;
            canvas.set(x, y, z, arch ? decay.wear(wall, x, y, z) : y < site.seaLevel() && flooded(level, y) ? "water" : AIR);
        }
        canvas.set(x, level + height, z, decay.wear(hall ? "smooth_stone" : wall, x, level + height, z));
        if (hall && across > BED_WIDTH) {
            canvas.set(x, level, z, across < BED_WIDTH + 1 ? "yellow_concrete" : Math.floorMod(x + z, 2) == 0 ? "polished_andesite" : "smooth_stone");
            boolean pillar = across > 5.4 && across < 6.5 && Math.floorMod(along, 7) == 0;
            for (int y = level + 1; y < level + height && pillar; y++) {
                canvas.set(x, y, z, y == level + 3 ? colour(line) + "_concrete" : "quartz_pillar");
            }
        }
        if (Math.floorMod(along, 14) == 0 && across < 0.8) {
            canvas.set(x, level + height - 1, z, decay.intact || decay.roll(along, 3, i) < 0.12 ? "sea_lantern" : "light_gray_stained_glass");
        } else if (!decay.intact && decay.roll(x, 4, z) < 0.012) {
            canvas.set(x, level + height - 1, z, "cobweb");
        }
    }

    boolean isWet(int y) {
        return y < site.seaLevel() && flooded(y, y);
    }

    /** Low sections of a drowned city's subway are full of water. */
    private boolean flooded(int level, int y) {
        return Ground.isSunk(site.identity, site.decay.damage) && site.layout.cavern() == null && y < level + 2;
    }

    private static String colour(Line line) {
        return switch (line.name()) {
            case "Red Line", "Wrath Line" -> "red";
            case "Blue Line" -> "blue";
            case "Green Line", "Envy Line" -> "green";
            default -> "orange";
        };
    }

    /** A corridor from the stairs to each platform: first the longer way, then the shorter, sloping until it is level. */
    private void passages(Canvas canvas, Shaft shaft) {
        for (int[] landing : shaft.landings) {
            int fromX = shaft.x;
            int fromZ = shaft.z;
            boolean alongX = doorSide(shaft, landing) % 2 == 1;
            int firstLeg = Math.max(Math.abs(landing[0] - fromX), Math.abs(landing[1] - fromZ));
            int slope = doorstep(shaft, landing) - landing[2];
            for (int x = Math.max(canvas.minX(), Math.min(fromX, landing[0]) - 2); x <= Math.min(canvas.minX() + 15, Math.max(fromX, landing[0]) + 2); x++) {
                for (int z = Math.max(canvas.minZ(), Math.min(fromZ, landing[1]) - 2); z <= Math.min(canvas.minZ() + 15, Math.max(fromZ, landing[1]) + 2); z++) {
                    int across = alongX ? Math.min(Math.abs(z - fromZ), Math.abs(x - landing[0])) : Math.min(Math.abs(x - fromX), Math.abs(z - landing[1]));
                    if (across > 2 || isDug(x, z, landing) || Math.abs(x - shaft.x) < SHAFT && Math.abs(z - shaft.z) < SHAFT) {
                        continue;
                    }
                    int forward = Math.abs(alongX ? x - fromX : z - fromZ);
                    int sideways = Math.abs(alongX ? z - fromZ : x - fromX);
                    int walked = (sideways <= 2 ? Math.min(firstLeg, forward) : firstLeg + sideways) - SHAFT;
                    int floor = landing[2] + Integer.signum(slope) * Math.max(0, Math.abs(slope) - Math.max(0, walked));
                    for (int y = floor - 1; y <= floor + 3; y++) {
                        boolean shell = across == 2 || y == floor - 1 || y == floor + 3;
                        canvas.set(x, y, z, shell ? y == floor - 1 ? "smooth_stone" : "white_concrete" : AIR);
                    }
                }
            }
        }
    }

    /** True where the line that stops at this landing already dug out its hall or tunnel. */
    private boolean isDug(int x, int z, int[] landing) {
        Lines.Hit<Track> hit = nearest(site.layout.subway().lines().get(landing[3]), x, z);
        return hit != null && Math.abs(hit.across()) <= (isHall(hit) ? HALL_WIDTH : TUNNEL_WIDTH);
    }

    private static boolean isHall(Lines.Hit<Track> hit) {
        double[] fromStation = hit.segment().owner().fromStation;
        int i = hit.segment().index();
        return fromStation[i - 1] + (fromStation[i] - fromStation[i - 1]) * hit.t() < HALL_LENGTH;
    }

    /** Steps wind around a central pillar, one block down per block walked. */
    static final int[][] SPIRAL = {{-2, -2}, {-1, -2}, {0, -2}, {1, -2}, {2, -2}, {2, -1}, {2, 0}, {2, 1}, {2, 2},
            {1, 2}, {0, 2}, {-1, 2}, {-2, 2}, {-2, 1}, {-2, 0}, {-2, -1}};

    private void stairs(Canvas canvas, Shaft shaft) {
        for (int dx = -SHAFT; dx <= SHAFT; dx++) {
            for (int dz = -SHAFT; dz <= SHAFT; dz++) {
                int x = shaft.x + dx;
                int z = shaft.z + dz;
                if (x < canvas.minX() || z < canvas.minZ() || x > canvas.minX() + 15 || z > canvas.minZ() + 15) {
                    continue;
                }
                int ring = Math.max(Math.abs(dx), Math.abs(dz));
                int step = -1;
                for (int i = 0; i < SPIRAL.length; i++) {
                    step = SPIRAL[i][0] == dx && SPIRAL[i][1] == dz ? i : step;
                }
                canvas.set(x, shaft.bottom - 1, z, "smooth_stone");
                for (int y = shaft.bottom; y < shaft.top; y++) {
                    int below = shaft.top - 1 - y;
                    if (ring == SHAFT) {
                        boolean door = opening(shaft, dx, dz, y);
                        canvas.set(x, y, z, door ? AIR : "white_concrete");
                    } else if (ring == 2) {
                        // Two steps per block down keep the ceiling out of the way
                        int turn = Math.floorMod(below * 2, SPIRAL.length);
                        canvas.set(x, y, z, step == turn ? "smooth_stone" : step == turn + 1 ? "smooth_stone_slab" : AIR);
                    } else {
                        canvas.set(x, y, z, ring == 1 ? "light_gray_concrete" : below % 9 == 4 ? "sea_lantern" : "light_gray_concrete");
                    }
                }
                for (int y = shaft.top; y < shaft.top + 4; y++) {
                    boolean post = Math.abs(dx) == SHAFT && Math.abs(dz) == SHAFT;
                    boolean rail = ring == SHAFT && !(dz == -SHAFT && Math.abs(dx) < SHAFT) && y == shaft.top;
                    canvas.set(x, y, z, y == shaft.top + 3 ? ring == SHAFT ? "cyan_concrete_slab" : "light_blue_stained_glass"
                            : post ? "cyan_concrete" : rail ? "iron_bars" : AIR);
                }
                if (ring <= 1) {
                    canvas.set(x, shaft.top - 1, z, "smooth_stone");
                }
                if (dz == -SHAFT) {
                    canvas.set(x, shaft.top - 1, z, "smooth_stone");
                }
            }
        }
    }

    /** Doorways where the passages leave, on the side they set off towards. */
    private static boolean opening(Shaft shaft, int dx, int dz, int y) {
        for (int[] landing : shaft.landings) {
            int step = doorstep(shaft, landing);
            int side = doorSide(shaft, landing);
            // Tall enough to come through from the steps above
            if (y >= step && y <= step + 3 && dx * SIDES[side][0] + dz * SIDES[side][1] == SHAFT && Math.abs(dx * SIDES[side][1] + dz * SIDES[side][0]) <= 1) {
                return true;
            }
        }
        return false;
    }

    private static final int[][] SIDES = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};

    private static int doorSide(Shaft shaft, int[] landing) {
        boolean alongX = Math.abs(landing[0] - shaft.x) >= Math.abs(landing[1] - shaft.z);
        return alongX ? landing[0] > shaft.x ? 1 : 3 : landing[1] > shaft.z ? 2 : 0;
    }

    /** Height of the stairs where they pass the door to this landing, as close to the landing's own as they get. */
    private static int doorstep(Shaft shaft, int[] landing) {
        if (landing[2] == shaft.bottom) {
            return shaft.bottom;
        }
        // The steps in the middle of each side are numbers 2, 6, 10 and 14 of the spiral, and it takes two to go down one
        int step = shaft.top - 1 - doorSide(shaft, landing) * 2;
        return Math.max(shaft.bottom, step - Math.round((step - landing[2]) / 8f) * 8);
    }
}
