package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.Street.Vec;
import io.github.trentmkelly.abandonedcities.planner.Subway;
import io.github.trentmkelly.abandonedcities.planner.Subway.Line;
import io.github.trentmkelly.abandonedcities.planner.Subway.Station;

import java.util.ArrayList;
import java.util.List;

import static io.github.trentmkelly.abandonedcities.builder.Decay.AIR;

/**
 * Tunnels, stations and the stairs down to them. Tunnels are described by distance across and along the track, so
 * stations work at any angle. Each line runs at its own depth, so lines can cross anywhere.
 */
final class SubwayBuilder {

    private static final int FIRST_DEPTH = 15;
    private static final int LINE_DEPTH = 9;
    private static final int HALL_LENGTH = 24;
    private static final double HALL_WIDTH = 7.5;
    private static final double TUNNEL_WIDTH = 3.5;
    private static final int SHAFT = 3;

    /** @param level  y of the track bed's surface at each point */
    private record Track(Line line, double[] level, double[] fromStation) {
    }

    /**
     * Stairs winding down around a pillar.
     *
     * @param landings  y of the platform each connecting passage meets, with the point it leads to
     */
    private record Shaft(Station station, int x, int z, int top, int bottom, List<int[]> landings) {
    }

    private final Site site;
    private final Lines<Track> tracks = new Lines<>(12);
    private final List<Shaft> shafts = new ArrayList<>();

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
            for (int stop : line.stops()) {
                Station station = subway.stations().get(stop);
                int best = 0;
                for (int i = 0; i < line.track().size(); i++) {
                    if (distance(line.track().get(i), station) < distance(line.track().get(best), station)) {
                        best = i;
                    }
                }
                landings.get(stop).add(new int[]{station.x(), station.z(), (int) Math.round(track.level[best]) + 1});
            }
        }
        for (int i = 0; i < subway.stations().size(); i++) {
            Shaft shaft = landings.get(i).isEmpty() ? null : sink(subway.stations().get(i), landings.get(i));
            if (shaft != null) {
                shafts.add(shaft);
            }
        }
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
                double score = Math.abs(Math.hypot(dx, dz) - 12);
                for (int cx = -SHAFT; cx <= SHAFT; cx += 2) {
                    for (int cz = -SHAFT; cz <= SHAFT; cz += 2) {
                        score += lots.isBuilt(x + cx, z + cz) ? 40 : lots.roadAt(x + cx, z + cz) != null ? 4 : 0;
                    }
                }
                // The way in is from the north
                for (int cx = -SHAFT; cx <= SHAFT; cx++) {
                    score += lots.isBuilt(x + cx, z - SHAFT - 1) || lots.isBuilt(x + cx, z - SHAFT - 2) ? 15 : 0;
                }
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
    }

    private void tunnel(Canvas canvas, int x, int z, Line line) {
        Lines.Hit<Track> hit = null;
        for (Lines.Segment<Track> segment : tracks.near(x + 0.5, z + 0.5)) {
            if (segment.owner().line == line) {
                Lines.Hit<Track> next = Lines.hit(segment, x + 0.5, z + 0.5);
                hit = hit == null || Math.abs(next.across()) < Math.abs(hit.across()) ? next : hit;
            }
        }
        if (hit == null || Math.abs(hit.across()) > HALL_WIDTH + 1) {
            return;
        }
        Track track = hit.segment().owner();
        int i = hit.segment().index();
        int level = (int) Math.round(track.level[i - 1] + (track.level[i] - track.level[i - 1]) * hit.t());
        double fromStation = track.fromStation[i - 1] + (track.fromStation[i] - track.fromStation[i - 1]) * hit.t();
        boolean hall = fromStation < HALL_LENGTH;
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
        canvas.set(x, level - 1, z, hall && across > 2.6 ? "smooth_stone" : decay.roll(x, level, z) < 0.6 ? "gravel" : "coarse_dirt");
        for (int y = level; y < level + height; y++) {
            // A rounded roof
            boolean arch = y == level + height - 1 && across > width - 1.2;
            canvas.set(x, y, z, arch ? decay.wear(wall, x, y, z) : y < site.seaLevel() && flooded(x, z, level, y) ? "water" : AIR);
        }
        canvas.set(x, level + height, z, decay.wear(hall ? "smooth_stone" : wall, x, level + height, z));
        if (hall && across > 2.6) {
            canvas.set(x, level, z, across < 3.6 ? "yellow_concrete" : Math.floorMod(x + z, 2) == 0 ? "polished_andesite" : "smooth_stone");
            boolean pillar = across > 4.4 && across < 5.5 && Math.floorMod(along, 7) == 0;
            for (int y = level + 1; y < level + height && pillar; y++) {
                canvas.set(x, y, z, y == level + 3 ? colour(line) + "_concrete" : "quartz_pillar");
            }
        } else if (across > 0.8 && across < 1.9 && decay.roll(x, 2, z) > 0.12) {
            boolean eastWest = Math.abs(hit.segment().x2() - hit.segment().x1()) > Math.abs(hit.segment().z2() - hit.segment().z1());
            canvas.set(x, level, z, "rail[shape=" + (eastWest ? "east_west" : "north_south") + "]");
        }
        if (Math.floorMod(along, 14) == 0 && across < 0.8) {
            canvas.set(x, level + height - 1, z, decay.roll(along, 3, i) < 0.12 ? "sea_lantern" : "light_gray_stained_glass");
        } else if (decay.roll(x, 4, z) < 0.012) {
            canvas.set(x, level + height - 1, z, "cobweb");
        }
    }

    /** Low sections of a drowned city's subway are full of water. */
    private boolean flooded(int x, int z, int level, int y) {
        return site.decay.ending.equals("flood") && y < level + 2;
    }

    private static String colour(Line line) {
        return switch (line.name()) {
            case "Red Line" -> "red";
            case "Blue Line" -> "blue";
            case "Green Line" -> "green";
            default -> "orange";
        };
    }

    /** A corridor from the foot of the stairs to each platform: first along x, then along z. */
    private void passages(Canvas canvas, Shaft shaft) {
        for (int[] landing : shaft.landings) {
            int fromX = shaft.x;
            int fromZ = shaft.z;
            for (int x = Math.max(canvas.minX(), Math.min(fromX, landing[0]) - 2); x <= Math.min(canvas.minX() + 15, Math.max(fromX, landing[0]) + 2); x++) {
                for (int z = Math.max(canvas.minZ(), Math.min(fromZ, landing[1]) - 2); z <= Math.min(canvas.minZ() + 15, Math.max(fromZ, landing[1]) + 2); z++) {
                    int across = Math.min(Math.abs(z - fromZ), Math.abs(x - landing[0]));
                    if (across > 2 || inHall(x, z, landing) || Math.abs(x - shaft.x) < SHAFT && Math.abs(z - shaft.z) < SHAFT) {
                        continue;
                    }
                    for (int y = landing[2] - 1; y <= landing[2] + 3; y++) {
                        boolean shell = across == 2 || y == landing[2] - 1 || y == landing[2] + 3;
                        canvas.set(x, y, z, shell ? y == landing[2] - 1 ? "smooth_stone" : "white_concrete" : AIR);
                    }
                }
            }
        }
    }

    private boolean inHall(int x, int z, int[] landing) {
        for (Lines.Segment<Track> segment : tracks.near(x + 0.5, z + 0.5)) {
            Lines.Hit<Track> next = Lines.hit(segment, x + 0.5, z + 0.5);
            Track track = segment.owner();
            boolean hall = track.fromStation[segment.index() - 1] + (track.fromStation[segment.index()] - track.fromStation[segment.index() - 1]) * next.t() < HALL_LENGTH;
            if (hall && Math.abs(track.level[segment.index()] + 1 - landing[2]) < 1 && Math.abs(next.across()) <= HALL_WIDTH) {
                return true;
            }
        }
        return false;
    }

    /** Steps wind around a central pillar, one block down per block walked. */
    private static final int[][] SPIRAL = {{-2, -2}, {-1, -2}, {0, -2}, {1, -2}, {2, -2}, {2, -1}, {2, 0}, {2, 1}, {2, 2},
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
            if (y < landing[2] || y > landing[2] + 2) {
                continue;
            }
            int towardsX = Integer.signum(landing[0] - shaft.x);
            int towardsZ = Integer.signum(landing[1] - shaft.z);
            boolean first = Math.abs(landing[0] - shaft.x) >= SHAFT;
            if (first ? dx == towardsX * SHAFT && Math.abs(dz) <= 1 : dz == towardsZ * SHAFT && Math.abs(dx + shaft.x - landing[0]) <= 1) {
                return true;
            }
        }
        return false;
    }
}
