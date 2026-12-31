package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.builder.IslandMap.Isle;
import io.github.trentmkelly.abandonedcities.planner.BrokenCity;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Deque;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/** Which islands belong to a city in the End, and where its bridges are. */
final class Crossings {

    /** A place for a bridge, from the edge of one island to the edge of another. Heights are those of feet, in halves. */
    record Gap(int a, int b, double x1, double z1, double x2, double z2, int from, int to, double score) {

        double length() {
            return Math.hypot(x2 - x1, z2 - z1);
        }

        /** Whether two bridges would come closer to each other than this. */
        boolean isNear(Gap other, double room) {
            for (int i = 0; i <= 12; i++) {
                double t = i / 12.0;
                Lines.Segment<Gap> line = new Lines.Segment<>(other, 0, other.x1, other.z1, other.x2, other.z2, 0);
                if (Math.abs(Lines.hit(line, x1 + (x2 - x1) * t, z1 + (z2 - z1) * t).across()) < room) {
                    return true;
                }
            }
            // Long ones may cross in between
            double side1 = side(other, x1, z1) * side(other, x2, z2);
            double side2 = side(this, other.x1, other.z1) * side(this, other.x2, other.z2);
            return side1 < 0 && side2 < 0;
        }

        private static double side(Gap line, double x, double z) {
            return (line.x2 - line.x1) * (z - line.z1) - (line.z2 - line.z1) * (x - line.x1);
        }
    }

    private static final double LONGEST = 148;
    private static final double SHORTEST = 13;
    /** Bridges to islands that hold only one small thing are never longer than this. */
    private static final double SHORT = 62;
    /** Blocks between two bridges. */
    private static final int APART = 18;
    /** A second bridge between the same islands is at least this far from the first. */
    private static final int SECOND = 90;
    private static final int MOST_SMALL = 5;
    private static final int LARGE_AREA = 700;
    static final double LARGE_ROOM = 9;
    private static final double SMALL_ROOM = 4;
    /** Nothing is built further than this from the middle. */
    static final int EDGE = 296;

    final IslandMap land;
    final Isle main;
    /** Every island of the city by its number, the largest among them. */
    final List<Isle> isles = new ArrayList<>();
    final List<Gap> gaps = new ArrayList<>();
    /** Where its people first set foot, or null if there is no room for that. */
    final Isle arrival;
    /** The age of the houses on each island: 1, 2 or 3. */
    final int[] ages;
    private final BrokenCity city;
    private final Rand rand;
    private final List<List<int[]>> rims = new ArrayList<>();

    Crossings(BrokenCity city, IslandMap land, Rand rand) {
        this.city = city;
        this.land = land;
        this.rand = rand;
        this.ages = new int[land.isles.size()];
        this.main = land.isles.stream().max(Comparator.comparingDouble(isle -> Math.min(isle.room(), 40) - Math.hypot(isle.x() - city.x(), isle.z() - city.z()) / 12)).orElseThrow();
        connect();
        int[] hops = hops(main.number());
        this.arrival = isles.stream().filter(isle -> isle != main && isle.room() >= 15).max(Comparator.comparingDouble(isle -> hops[isle.number()] * 90
                + Math.hypot(isle.x() - main.x(), isle.z() - main.z()))).orElse(null);
        int[] away = hops(arrival != null ? arrival.number() : main.number());
        int furthest = isles.stream().mapToInt(isle -> away[isle.number()]).max().orElse(0);
        for (Isle isle : isles) {
            ages[isle.number()] = arrival == null ? 2 : isle == arrival ? 1 : isle == main ? 2 : 1 + Math.min(2, away[isle.number()] * 3 / (furthest + 1));
        }
    }

    boolean isSmall(Isle isle) {
        return isle.room() < LARGE_ROOM || isle.area() < LARGE_AREA;
    }

    /** Bridges from one island to every other, or -1 for those that cannot be reached. */
    int[] hops(int from) {
        int[] hops = new int[land.isles.size()];
        Arrays.fill(hops, -1);
        hops[from] = 0;
        Deque<Integer> open = new ArrayDeque<>(List.of(from));
        while (!open.isEmpty()) {
            int next = open.pop();
            for (Gap gap : gaps) {
                int other = gap.a == next ? gap.b : gap.b == next ? gap.a : -1;
                if (other >= 0 && hops[other] < 0) {
                    hops[other] = hops[next] + 1;
                    open.addLast(other);
                }
            }
        }
        return hops;
    }

    long bridgesTo(Isle isle) {
        return gaps.stream().filter(gap -> gap.a == isle.number() || gap.b == isle.number()).count();
    }

    private void connect() {
        List<Isle> nodes = new ArrayList<>();
        for (Isle isle : land.isles) {
            if (isle == main || isle.room() >= SMALL_ROOM && Math.hypot(isle.x() - city.x(), isle.z() - city.z()) < 262) {
                nodes.add(isle);
            }
        }
        List<int[]> bounds = new ArrayList<>();
        for (Isle isle : nodes) {
            rims.add(new ArrayList<>());
            bounds.add(new int[]{Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MIN_VALUE, Integer.MIN_VALUE});
        }
        int[] place = new int[land.isles.size()];
        Arrays.fill(place, -1);
        for (int i = 0; i < nodes.size(); i++) {
            place[nodes.get(i).number()] = i;
        }
        for (int x = land.minX + 8; x < land.minX + land.size - 8; x++) {
            for (int z = land.minZ + 8; z < land.minZ + land.size - 8; z++) {
                int isle = land.isle(x, z);
                if (isle >= 0 && place[isle] >= 0 && (x + z * 2) % 3 == 0 && land.inland(x, z) <= 1 && Math.hypot(x - city.x(), z - city.z()) < EDGE - 12) {
                    rims.get(place[isle]).add(new int[]{x, z});
                    int[] box = bounds.get(place[isle]);
                    box[0] = Math.min(box[0], x);
                    box[1] = Math.min(box[1], z);
                    box[2] = Math.max(box[2], x);
                    box[3] = Math.max(box[3], z);
                }
            }
        }
        List<Gap> all = new ArrayList<>();
        for (int i = 0; i < nodes.size(); i++) {
            for (int k = i + 1; k < nodes.size(); k++) {
                int[] a = bounds.get(i);
                int[] b = bounds.get(k);
                boolean small = isSmall(nodes.get(i)) && nodes.get(i) != main || isSmall(nodes.get(k)) && nodes.get(k) != main;
                double longest = small ? SHORT : LONGEST;
                if (Math.max(b[0] - a[2], a[0] - b[2]) > longest || Math.max(b[1] - a[3], a[1] - b[3]) > longest) {
                    continue;
                }
                Gap first = closest(nodes.get(i), nodes.get(k), rims.get(i), rims.get(k), longest, null);
                if (first != null) {
                    all.add(first);
                    Gap second = small ? null : closest(nodes.get(i), nodes.get(k), rims.get(i), rims.get(k), longest, first);
                    if (second != null) {
                        all.add(second);
                    }
                }
            }
        }
        all.sort(Comparator.comparingDouble(Gap::score));
        // As few bridges as possible first, the shortest ones. Small islands come last, and nothing leads across them
        List<Gap> rest = new ArrayList<>();
        for (Gap gap : all) {
            if (!isSmallGap(gap) && hops(gap.a)[gap.b] < 0 && isClear(gap)) {
                gaps.add(gap);
            } else {
                rest.add(gap);
            }
        }
        int[] reached = hops(main.number());
        gaps.removeIf(gap -> reached[gap.a] < 0);
        int more = 1 + gaps.size() / 2;
        for (Gap gap : rest) {
            if (more > 0 && !isSmallGap(gap) && reached[gap.a] >= 0 && reached[gap.b] >= 0 && isClear(gap) && (hops(gap.a)[gap.b] >= 3 || rand.chance(0.4))) {
                gaps.add(gap);
                more--;
            }
        }
        int small = MOST_SMALL;
        for (Gap gap : rest) {
            int[] now = hops(main.number());
            boolean fromCity = now[gap.a] >= 0 && !isSmall(land.isles.get(gap.a)) && now[gap.b] < 0 || now[gap.b] >= 0 && !isSmall(land.isles.get(gap.b)) && now[gap.a] < 0;
            if (small > 0 && isSmallGap(gap) && fromCity && isClear(gap)) {
                gaps.add(gap);
                small--;
            }
        }
        int[] end = hops(main.number());
        nodes.stream().filter(isle -> end[isle.number()] >= 0).forEach(isles::add);
    }

    private boolean isSmallGap(Gap gap) {
        return isSmall(land.isles.get(gap.a)) || isSmall(land.isles.get(gap.b));
    }

    private boolean isClear(Gap gap) {
        return gaps.stream().noneMatch(other -> gap.isNear(other, APART));
    }

    /** The best place for a bridge between two islands, or null. */
    private Gap closest(Isle a, Isle b, List<int[]> from, List<int[]> to, double longest, Gap first) {
        Gap best = null;
        for (int[] p : from) {
            if (first != null && Math.hypot(p[0] - first.x1, p[1] - first.z1) < SECOND) {
                continue;
            }
            for (int[] q : to) {
                double length = Math.hypot(p[0] - q[0], p[1] - q[1]);
                if (length < SHORTEST || length > longest || best != null && length >= best.score || first != null && Math.hypot(q[0] - first.x2, q[1] - first.z2) < SECOND) {
                    continue;
                }
                double dx = (q[0] - p[0]) / length;
                double dz = (q[1] - p[1]) / length;
                int high = foot(p[0], p[1], -dx, -dz);
                int other = foot(q[0], q[1], dx, dz);
                double steep = Math.abs(high - other);
                double score = length + steep * 1.2 + Rand.roll(city.luck(), p[0] + q[0], 8, p[1] + q[1]) * 6;
                if (high < 0 || other < 0 || steep > length * 0.3 || best != null && score >= best.score || !isOpen(p, dx, dz, length, Math.min(high, other), a.number(), b.number())) {
                    continue;
                }
                best = new Gap(a.number(), b.number(), p[0] + 0.5, p[1] + 0.5, q[0] + 0.5, q[1] + 0.5, high * 2, other * 2, score);
            }
        }
        return best;
    }

    /** Height at which a bridge would begin here, or -1 if the land cannot carry one. */
    private int foot(int x, int z, double dx, double dz) {
        for (int back = 2; back <= Span.GRIP + 3; back += 3) {
            for (int side = -2; side <= 2; side += 2) {
                int px = (int) Math.round(x + dx * back - dz * side);
                int pz = (int) Math.round(z + dz * back + dx * side);
                if (!land.isLand(px, pz) || land.top(px, pz) - land.under(px, pz) < 5) {
                    return -1;
                }
            }
        }
        int px = (int) Math.round(x + dx * Span.GRIP);
        int pz = (int) Math.round(z + dz * Span.GRIP);
        return land.inland(px, pz) < 3 ? -1 : (int) Math.round(land.smooth(px, pz, 2));
    }

    /** No other island in the way, and no hill on these two. */
    private boolean isOpen(int[] from, double dx, double dz, double length, int feet, int a, int b) {
        for (double u = 3; u < length - 2; u += 2) {
            for (int side = -6; side <= 6; side += 6) {
                int x = (int) Math.round(from[0] + dx * u - dz * side);
                int z = (int) Math.round(from[1] + dz * u + dx * side);
                int isle = land.isle(x, z);
                if (isle >= 0 && (isle != a && isle != b || land.top(x, z) > feet || side == 0 && u > 8 && u < length - 8)) {
                    return false;
                }
            }
        }
        return true;
    }
}
