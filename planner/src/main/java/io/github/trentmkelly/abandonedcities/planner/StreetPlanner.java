package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.CityPlan.District;
import io.github.trentmkelly.abandonedcities.planner.CityPlan.Landmark;
import io.github.trentmkelly.abandonedcities.planner.Street.Kind;
import io.github.trentmkelly.abandonedcities.planner.Street.Vec;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.Predicate;

/** Grows streets off the highways, then more streets off those, always along the {@link StreetField}. */
final class StreetPlanner {

    private static final double STEP = 6;
    private static final int BUCKET = 32;
    private static final int LONGEST_CITY_BRIDGE = 170;
    /** From the middle of the main square to the middle of the street around it. */
    static final int PLAZA_RADIUS = 17;

    private record Mark(double x, double z, double dirX, double dirZ, int street) {
    }

    private record Seed(double x, double z, double angle) {
    }

    private final CityPlan plan;
    private final City city;
    private final List<Highway> highways;
    private final Rand rand;
    private final StreetField field;
    private final List<Street> streets = new ArrayList<>();
    private final List<Mark>[] marks;
    private final int buckets;

    @SuppressWarnings("unchecked")
    StreetPlanner(long seed, CityPlan plan, List<Highway> highways) {
        this.plan = plan;
        this.city = plan.city();
        this.highways = highways;
        this.rand = Rand.at(seed, "streets", city.cellX(), city.cellZ());
        this.field = new StreetField(rand, plan);
        this.buckets = plan.width() / BUCKET + 1;
        this.marks = new List[buckets * buckets];
    }

    List<Street> plan() {
        plaza();
        mainRoads();
        grow(Kind.AVENUE, List.copyOf(streets));
        aroundLandmarks();
        grow(Kind.STREET, List.copyOf(streets));
        fillGaps();
        connect();
        if (city.identity().quirk().id().equals("canals")) {
            digCanals();
        }
        return streets;
    }

    /** A ring in the middle, where the oldest roads meet. */
    private void plaza() {
        List<Vec> ring = new ArrayList<>();
        for (int i = 0; i <= 20; i++) {
            double angle = Math.PI * 2 * i / 20;
            ring.add(new Vec(city.x() + Math.cos(angle) * PLAZA_RADIUS, city.z() + Math.sin(angle) * PLAZA_RADIUS));
        }
        add(Kind.STREET, ring);
    }

    private void mainRoads() {
        boolean grand = city.identity().quirk().id().equals("great_avenue");
        for (Highway highway : highways) {
            List<Road.Point> points = highway.road().points();
            if (!highway.from().equals(city)) {
                points = points.reversed();
            }
            List<Vec> inside = new ArrayList<>();
            double straight = 0;
            for (Road.Point point : points.subList(0, plan.pointsInside(points))) {
                Vec vec = new Vec(point.x(), point.z());
                double distance = vec.distanceTo(city.x(), city.z());
                if (distance < PLAZA_RADIUS) {
                    continue;
                }
                straight = distance;
                inside.add(vec);
            }
            // The first one gets to be the showpiece
            add(grand && straight > 200 ? Kind.GRAND_AVENUE : Kind.HIGHWAY, inside);
            grand = grand && straight <= 200;
        }
        if (streets.size() < 3) {
            double angle = field.angleAt(city.x() + PLAZA_RADIUS, city.z());
            for (int i = 0; i < 4; i++) {
                double heading = angle + i * Math.PI / 2;
                add(Kind.AVENUE, trace(Kind.AVENUE, new Seed(city.x() + Math.cos(heading) * PLAZA_RADIUS,
                        city.z() + Math.sin(heading) * PLAZA_RADIUS, heading)));
            }
        }
    }

    /** Gives every specialty building a street on each side it can. */
    private void aroundLandmarks() {
        for (Landmark landmark : plan.landmarks()) {
            double r = landmark.type().size() / 2.0 + 7;
            double[][] corners = {{-r, -r}, {r, -r}, {r, r}, {-r, r}, {-r, -r}};
            for (int side = 0; side < 4; side++) {
                List<Vec> line = new ArrayList<>();
                boolean clear = true;
                double dirX = Math.signum(corners[side + 1][0] - corners[side][0]);
                double dirZ = Math.signum(corners[side + 1][1] - corners[side][1]);
                for (double t = 0; t <= r * 2; t += Math.min(STEP, r)) {
                    Vec vec = new Vec(landmark.x() + corners[side][0] + dirX * t, landmark.z() + corners[side][1] + dirZ * t);
                    clear &= plan.contains(vec.x(), vec.z()) && !inPlot(vec.x(), vec.z(), Kind.STREET)
                            && !crowded(vec.x(), vec.z(), dirX, dirZ, 16);
                    line.add(vec);
                }
                if (clear) {
                    line.add(new Vec(landmark.x() + corners[side + 1][0], landmark.z() + corners[side + 1][1]));
                    add(Kind.STREET, line);
                }
            }
        }
    }

    private void grow(Kind kind, List<Street> from) {
        Deque<Street> open = new ArrayDeque<>(from);
        while (!open.isEmpty()) {
            for (Seed seed : seedsAlong(open.poll(), kind)) {
                Kind actual = kind == Kind.STREET && plan.districtAt((int) seed.x, (int) seed.z) == District.OLD_CORE
                        ? Kind.LANE : kind;
                List<Vec> line = trace(actual, seed);
                double shortest = spacing(kind, seed.x, seed.z) * 0.6;
                if (new Street(actual, line).length() >= shortest) {
                    open.add(add(actual, line));
                }
            }
        }
    }

    /** Runs streets through any empty land that is left, starting near the centre so that they reach outwards. */
    private void fillGaps() {
        List<Vec> spots = new ArrayList<>();
        for (int x = plan.minX() + 12; x < plan.minX() + plan.width(); x += 24) {
            for (int z = plan.minZ() + 12; z < plan.minZ() + plan.width(); z += 24) {
                if (plan.contains(x, z) && !inPlot(x, z, Kind.STREET)) {
                    spots.add(new Vec(x, z));
                }
            }
        }
        spots.sort(Comparator.comparingDouble(spot -> spot.distanceTo(city.x(), city.z())));
        for (Vec spot : spots) {
            double spacing = spacing(Kind.STREET, spot.x(), spot.z());
            if (search(spot.x(), spot.z(), spacing * 0.72, mark -> true) != null) {
                continue;
            }
            Kind kind = plan.districtAt((int) spot.x(), (int) spot.z()) == District.OLD_CORE ? Kind.LANE : Kind.STREET;
            double angle = field.angleAt(spot.x(), spot.z());
            List<Vec> best = List.of();
            for (int turn = 0; turn < 2; turn++) {
                double heading = angle + turn * Math.PI / 2;
                List<Vec> line = new ArrayList<>(trace(kind, new Seed(spot.x(), spot.z(), heading + Math.PI)).reversed());
                line.removeLast();
                line.addAll(trace(kind, new Seed(spot.x(), spot.z(), heading)));
                if (line.size() > best.size()) {
                    best = line;
                }
            }
            if (new Street(kind, best).length() >= spacing * 0.8) {
                grow(Kind.STREET, List.of(add(kind, best)));
            }
        }
    }

    /** Joins stray pieces of the network to the rest, and drops the ones that cannot be reached. */
    private void connect() {
        int[] group = new int[streets.size()];
        for (int i = 0; i < group.length; i++) {
            group[i] = i;
        }
        for (List<Mark> bucket : marks) {
            for (Mark mark : bucket == null ? List.<Mark>of() : bucket) {
                search(mark.x, mark.z, 9, other -> {
                    group[root(group, other.street)] = root(group, mark.street);
                    return false;
                });
            }
        }
        // The plaza is always the first street, and everything should lead there
        Set<Integer> lost = new HashSet<>();
        for (int i = 1; i < group.length; i++) {
            int stray = root(group, i);
            if (stray == root(group, 0) || lost.contains(stray)) {
                continue;
            }
            List<Vec> link = shortestLink(group, stray);
            if (link == null) {
                lost.add(stray);
            } else {
                streets.add(new Street(Kind.STREET, link));
                group[stray] = root(group, 0);
            }
        }
        List<Street> kept = new ArrayList<>();
        for (int i = 0; i < streets.size(); i++) {
            if (i >= group.length || !lost.contains(root(group, i))) {
                kept.add(streets.get(i));
            }
        }
        streets.clear();
        streets.addAll(kept);
    }

    /** The shortest straight street over dry land from a stray group to the main network, or null. */
    private List<Vec> shortestLink(int[] group, int stray) {
        int main = root(group, 0);
        List<Vec> best = null;
        double shortest = 260;
        for (int i = 0; i < group.length; i++) {
            if (root(group, i) != stray) {
                continue;
            }
            for (Vec from : streets.get(i).points()) {
                double limit = shortest;
                Mark to = search(from.x(), from.z(), limit, mark -> root(group, mark.street) == main
                        && clearBetween(from.x(), from.z(), mark.x, mark.z));
                if (to != null) {
                    best = List.of(from, new Vec(to.x, to.z));
                    shortest = from.distanceTo(to.x, to.z);
                }
            }
        }
        return best;
    }

    private boolean clearBetween(double x, double z, double toX, double toZ) {
        int steps = (int) Math.ceil(Math.hypot(toX - x, toZ - z) / 4);
        for (int i = 1; i < steps; i++) {
            double px = x + (toX - x) * i / steps;
            double pz = z + (toZ - z) * i / steps;
            if (plan.isWater(px, pz) || inPlot(px, pz, Kind.STREET)) {
                return false;
            }
        }
        return true;
    }

    private static int root(int[] group, int i) {
        while (group[i] != i) {
            group[i] = group[group[i]];
            i = group[i];
        }
        return i;
    }

    /** Places along a street where side streets could start, on both sides. */
    private List<Seed> seedsAlong(Street street, Kind kind) {
        List<Seed> seeds = new ArrayList<>();
        List<Vec> points = street.points();
        double until = 0;
        for (int i = 1; i < points.size(); i++) {
            Vec a = points.get(i - 1);
            Vec b = points.get(i);
            until -= a.distanceTo(b);
            if (until <= 0) {
                double along = Math.atan2(b.z() - a.z(), b.x() - a.x());
                seeds.add(new Seed(b.x(), b.z(), along + Math.PI / 2));
                seeds.add(new Seed(b.x(), b.z(), along - Math.PI / 2));
                until = spacing(kind, b.x(), b.z()) * rand.between(0.85, 1.25);
            }
        }
        return seeds;
    }

    private double spacing(Kind kind, double x, double z) {
        if (kind == Kind.AVENUE) {
            return 210;
        }
        return switch (plan.districtAt((int) x, (int) z)) {
            case OLD_CORE -> 42;
            case DOWNTOWN -> 66;
            case INDUSTRIAL -> 112;
            case SUBURB -> 74;
            default -> 60;
        };
    }

    private List<Vec> trace(Kind kind, Seed seed) {
        List<Vec> line = new ArrayList<>();
        double x = seed.x;
        double z = seed.z;
        double heading = nearestTurn(field.angleAt(x + Math.cos(seed.angle) * STEP, z + Math.sin(seed.angle) * STEP), seed.angle);
        line.add(new Vec(x, z));
        if (Math.abs(difference(heading, seed.angle)) > 0.7) {
            return line;
        }
        int limit = kind == Kind.AVENUE ? 400 : 130;
        for (int i = 0; i < limit; i++) {
            double wanted = nearestTurn(field.angleAt(x + Math.cos(heading) * STEP / 2, z + Math.sin(heading) * STEP / 2), heading);
            double turn = difference(wanted, heading);
            if (Math.abs(turn) > 0.6) {
                break;
            }
            heading += Math.max(-0.16, Math.min(0.16, turn));
            double dirX = Math.cos(heading);
            double dirZ = Math.sin(heading);
            double nx = x + dirX * STEP;
            double nz = z + dirZ * STEP;
            if (inPlot(nx, nz, kind)) {
                break;
            }
            if (!plan.contains(nx, nz)) {
                double bridge = kind == Kind.AVENUE && line.size() > 3 ? bridgeLength(x, z, dirX, dirZ) : 0;
                if (bridge == 0) {
                    break;
                }
                for (double t = STEP; t <= bridge; t += STEP) {
                    line.add(new Vec(x + dirX * t, z + dirZ * t));
                }
                x = line.getLast().x();
                z = line.getLast().z();
                continue;
            }
            double spacing = spacing(kind, nx, nz);
            if (crowded(nx, nz, dirX, dirZ, spacing * 0.62)) {
                Vec meet = join(nx, nz, dirX, dirZ, spacing * 0.95);
                if (meet != null && line.size() > 2 && !inPlot((nx + meet.x()) / 2, (nz + meet.z()) / 2, kind)) {
                    line.add(meet);
                }
                break;
            }
            x = nx;
            z = nz;
            line.add(new Vec(x, z));
        }
        return line;
    }

    /** Distance to dry city land straight ahead across water, or 0 if there is none close enough. */
    private double bridgeLength(double x, double z, double dirX, double dirZ) {
        boolean water = false;
        for (double t = STEP; t <= LONGEST_CITY_BRIDGE; t += STEP) {
            double nx = x + dirX * t;
            double nz = z + dirZ * t;
            water |= plan.isWater(nx, nz);
            if (plan.contains(nx, nz)) {
                return water && !inPlot(nx, nz, Kind.AVENUE) ? t : 0;
            }
        }
        return 0;
    }

    /** True if a street already runs roughly this way close by. */
    private boolean crowded(double x, double z, double dirX, double dirZ, double distance) {
        return search(x, z, distance, mark -> Math.abs(mark.dirX * dirX + mark.dirZ * dirZ) > 0.72) != null;
    }

    /** The nearest point of another street that lies ahead. */
    private Vec join(double x, double z, double dirX, double dirZ, double distance) {
        Mark mark = search(x, z, distance, m -> {
            double dx = m.x - x;
            double dz = m.z - z;
            return dx * dirX + dz * dirZ > 0.55 * Math.sqrt(dx * dx + dz * dz);
        });
        return mark == null ? null : new Vec(mark.x, mark.z);
    }

    private Mark search(double x, double z, double distance, Predicate<Mark> test) {
        Mark best = null;
        double bestDistance = distance * distance;
        int reach = (int) Math.ceil(distance / BUCKET);
        int bx = (int) ((x - plan.minX()) / BUCKET);
        int bz = (int) ((z - plan.minZ()) / BUCKET);
        for (int cx = Math.max(0, bx - reach); cx <= Math.min(buckets - 1, bx + reach); cx++) {
            for (int cz = Math.max(0, bz - reach); cz <= Math.min(buckets - 1, bz + reach); cz++) {
                List<Mark> bucket = marks[cx + cz * buckets];
                if (bucket == null) {
                    continue;
                }
                for (Mark mark : bucket) {
                    double d = (mark.x - x) * (mark.x - x) + (mark.z - z) * (mark.z - z);
                    if (d < bestDistance && test.test(mark)) {
                        bestDistance = d;
                        best = mark;
                    }
                }
            }
        }
        return best;
    }

    private Street add(Kind kind, List<Vec> points) {
        Street street = new Street(kind, points);
        if (points.size() < 2) {
            return street;
        }
        streets.add(street);
        for (int i = 1; i < points.size(); i++) {
            Vec a = points.get(i - 1);
            Vec b = points.get(i);
            double length = a.distanceTo(b);
            if (length < 0.01) {
                continue;
            }
            double dirX = (b.x() - a.x()) / length;
            double dirZ = (b.z() - a.z()) / length;
            for (double t = 0; t < length; t += STEP) {
                double x = a.x() + dirX * t;
                double z = a.z() + dirZ * t;
                int bx = (int) ((x - plan.minX()) / BUCKET);
                int bz = (int) ((z - plan.minZ()) / BUCKET);
                if (bx >= 0 && bz >= 0 && bx < buckets && bz < buckets) {
                    int bucket = bx + bz * buckets;
                    if (marks[bucket] == null) {
                        marks[bucket] = new ArrayList<>();
                    }
                    marks[bucket].add(new Mark(x, z, dirX, dirZ, streets.size() - 1));
                }
            }
        }
        return street;
    }

    /** True if a street through here would take something off the plot of a specialty building. */
    private boolean inPlot(double x, double z, Kind kind) {
        for (Landmark landmark : plan.landmarks()) {
            double r = (landmark.type().size() + kind.width) / 2.0 + kind.pavement + 1;
            if (Math.abs(x - landmark.x()) < r && Math.abs(z - landmark.z()) < r) {
                return true;
            }
        }
        return false;
    }

    /** Turns some streets close to the water into canals. */
    private void digCanals() {
        List<Integer> candidates = new ArrayList<>();
        for (int i = 0; i < streets.size(); i++) {
            Street street = streets.get(i);
            if (street.kind() == Kind.STREET && street.length() > 130
                    && nearWater(street.points().getFirst(), street.points().getLast())
                    && !nearWater(street.points().get(street.points().size() / 2))) {
                candidates.add(i);
            }
        }
        for (int i = candidates.size() - 1; i > 0; i--) {
            Collections.swap(candidates, i, rand.nextInt(i + 1));
        }
        for (int i : candidates.subList(0, Math.min(candidates.size(), 3 + candidates.size() / 4))) {
            streets.set(i, new Street(Kind.CANAL, streets.get(i).points()));
        }
    }

    private boolean nearWater(Vec... ends) {
        for (Vec end : ends) {
            for (int i = 0; i < 12; i++) {
                double angle = Math.PI * 2 * i / 12;
                if (plan.isWater(end.x() + Math.cos(angle) * 40, end.z() + Math.sin(angle) * 40)) {
                    return true;
                }
            }
        }
        return false;
    }

    /** Of the four directions of a crossing, the one closest to where we are already going. */
    private static double nearestTurn(double angle, double heading) {
        return angle + Math.round((heading - angle) / (Math.PI / 2)) * (Math.PI / 2);
    }

    private static double difference(double a, double b) {
        return Math.IEEEremainder(a - b, Math.PI * 2);
    }
}
