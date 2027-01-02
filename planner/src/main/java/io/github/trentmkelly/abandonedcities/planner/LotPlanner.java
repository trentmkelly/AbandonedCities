package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.CityPlan.District;
import io.github.trentmkelly.abandonedcities.planner.CityPlan.Landmark;
import io.github.trentmkelly.abandonedcities.planner.Lot.Use;
import io.github.trentmkelly.abandonedcities.planner.Street.Kind;
import io.github.trentmkelly.abandonedcities.planner.Street.Vec;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Deque;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/**
 * Paints the streets onto a grid, then splits whatever land they enclose into lots. Splits are square to the world,
 * so side walls stay straight and only street fronts have to follow a slanted or curved street.
 */
final class LotPlanner {

    private static final int CELL = LotMap.CELL;
    /** Width of the strip around the plot of a specialty building that belongs to it, if nothing else is there. */
    private static final int VERGE = 4;
    /** Shortest side of anything that is worth building, in cells. */
    private static final int LEAST_SIDE = 3;
    /** The most storeys for a building whose narrowest part is {@link #LEAST_SIDE} cells wide, one more, and so on. Wider ones may be as tall as they like. */
    private static final int[] TALLEST = {2, 5, 9};
    private static final int MAX_LOTS = Short.MAX_VALUE - 1;

    private final CityPlan plan;
    private final List<Street> streets;
    /** Roads that pass or leave, where nobody may build. */
    private final List<Street> reserved;
    /** Null under the open sky. */
    private final Cavern cavern;
    private final Rand rand;
    private final int size;
    private final short[] cells;
    private final boolean[] built;
    private final List<Lot> lots = new ArrayList<>();

    LotPlanner(long seed, CityPlan plan, List<Street> streets, List<Street> reserved, Cavern cavern) {
        this.plan = plan;
        this.cavern = cavern;
        this.streets = streets;
        this.reserved = reserved;
        this.rand = Rand.at(seed, "lots", plan.city().cellX(), plan.city().cellZ());
        this.size = plan.width() / CELL;
        this.cells = new short[size * size];
        this.built = new boolean[size * size];
    }

    LotMap plan() {
        for (Street road : reserved) {
            paint(road, road.kind() == Kind.HIGHWAY ? 10 : road.kind().width / 2.0 + 2, LotMap.RESERVED);
        }
        paintStreets();
        if (!plan.city().isTown()) {
            reservePlaza();
        }
        reserveLandmarks();
        boolean[] seen = new boolean[cells.length];
        for (int i = 0; i < cells.length; i++) {
            if (!seen[i] && isFree(i)) {
                divide(flood(i, seen));
            }
        }
        raiseTower();
        return new LotMap(plan.minX(), plan.minZ(), size, cells, built, lots);
    }

    /** The parts of a city's highways that leave its main roads behind. */
    static List<Street> beyond(CityPlan plan, List<Highway> highways) {
        return highways.stream().map(highway -> {
            List<Road.Point> points = highway.road().points();
            if (!highway.from().equals(plan.city())) {
                points = points.reversed();
            }
            return line(Kind.HIGHWAY, points.subList(Math.max(0, plan.pointsInside(points) - 1), points.size()));
        }).toList();
    }

    static Street line(Kind kind, List<Road.Point> points) {
        return new Street(kind, points.stream().map(point -> new Vec(point.x(), point.z())).toList());
    }

    private void paintStreets() {
        for (Street street : streets) {
            paint(street, street.kind().width / 2.0 + street.kind().pavement, LotMap.PAVEMENT);
        }
        for (Kind kind : Kind.values()) {
            for (Street street : streets) {
                if (street.kind() == kind) {
                    paint(street, kind.width / 2.0, (short) (LotMap.ROAD - kind.ordinal()));
                }
            }
        }
    }

    private void paint(Street street, double radius, short value) {
        List<Vec> points = street.points();
        for (int i = 1; i < points.size(); i++) {
            Vec a = points.get(i - 1);
            Vec b = points.get(i);
            int fromX = clamp((int) ((Math.min(a.x(), b.x()) - radius - plan.minX()) / CELL));
            int toX = clamp((int) ((Math.max(a.x(), b.x()) + radius - plan.minX()) / CELL));
            int fromZ = clamp((int) ((Math.min(a.z(), b.z()) - radius - plan.minZ()) / CELL));
            int toZ = clamp((int) ((Math.max(a.z(), b.z()) + radius - plan.minZ()) / CELL));
            double dx = b.x() - a.x();
            double dz = b.z() - a.z();
            double length2 = Math.max(1e-6, dx * dx + dz * dz);
            for (int cz = fromZ; cz <= toZ; cz++) {
                for (int cx = fromX; cx <= toX; cx++) {
                    double px = plan.minX() + (cx + 0.5) * CELL - a.x();
                    double pz = plan.minZ() + (cz + 0.5) * CELL - a.z();
                    double t = Math.max(0, Math.min(1, (px * dx + pz * dz) / length2));
                    double ox = px - dx * t;
                    double oz = pz - dz * t;
                    if (ox * ox + oz * oz <= radius * radius) {
                        cells[cx + cz * size] = value;
                    }
                }
            }
        }
    }

    /** The round space in the very middle, which the first street runs around, stays open. */
    private void reservePlaza() {
        List<Integer> plaza = new ArrayList<>();
        int middleX = (plan.city().x() - plan.minX()) / CELL;
        int middleZ = (plan.city().z() - plan.minZ()) / CELL;
        int reach = StreetPlanner.PLAZA_RADIUS / CELL;
        for (int cz = middleZ - reach; cz <= middleZ + reach; cz++) {
            for (int cx = middleX - reach; cx <= middleX + reach; cx++) {
                if (cells[cx + cz * size] == LotMap.NOTHING && Math.hypot(cx - middleX, cz - middleZ) <= reach) {
                    plaza.add(cx + cz * size);
                }
            }
        }
        if (!plaza.isEmpty()) {
            claim(toArray(plaza), Use.PLAZA, plan.districtAt(plan.city().x(), plan.city().z()), 0, -1);
        }
    }

    /** Claims each plot, with whatever is left between it and the pavement so that nobody else fences it off. */
    private void reserveLandmarks() {
        List<Landmark> landmarks = plan.landmarks();
        for (int n = 0; n < landmarks.size(); n++) {
            Landmark landmark = landmarks.get(n);
            int half = landmark.type().size() / 2;
            List<Integer> lot = new ArrayList<>();
            List<Integer> plot = new ArrayList<>();
            for (int z = landmark.z() - half - VERGE; z < landmark.z() + half + VERGE; z += CELL) {
                for (int x = landmark.x() - half - VERGE; x < landmark.x() + half + VERGE; x += CELL) {
                    int cx = (x - plan.minX()) / CELL;
                    int cz = (z - plan.minZ()) / CELL;
                    if (cx >= 0 && cz >= 0 && cx < size && cz < size && cells[cx + cz * size] == LotMap.NOTHING) {
                        lot.add(cx + cz * size);
                        if (x >= landmark.x() - half && x < landmark.x() + half && z >= landmark.z() - half && z < landmark.z() + half) {
                            plot.add(cx + cz * size);
                        }
                    }
                }
            }
            if (!plot.isEmpty()) {
                claim(toArray(lot), Use.LANDMARK, plan.districtAt(landmark.x(), landmark.z()), 3, n);
                plot.forEach(i -> built[i] = true);
            }
        }
    }

    private boolean isFree(int i) {
        return cells[i] == LotMap.NOTHING && plan.contains(x(i), z(i)) && plan.heightAt(x(i), z(i)) >= plan.seaLevel() + 0.5;
    }

    /** All free cells connected to this one. */
    private int[] flood(int start, boolean[] seen) {
        List<Integer> found = new ArrayList<>();
        Deque<Integer> open = new ArrayDeque<>();
        open.add(start);
        seen[start] = true;
        while (!open.isEmpty()) {
            int i = open.poll();
            found.add(i);
            int cx = i % size;
            for (int next : new int[]{cx > 0 ? i - 1 : -1, cx < size - 1 ? i + 1 : -1, i - size, i + size}) {
                if (next >= 0 && next < cells.length && !seen[next] && isFree(next)) {
                    seen[next] = true;
                    open.add(next);
                }
            }
        }
        return toArray(found);
    }

    private void divide(int[] block) {
        int middle = block[block.length / 2];
        District district = plan.districtAt(x(middle), z(middle));
        int area = block.length * CELL * CELL;
        if (area > 700 && area < 9000 && rand.chance(district == District.INDUSTRIAL ? 0.01 : 0.045)) {
            claim(block, Use.PARK, district, 0, -1);
            return;
        }
        split(block);
    }

    private void split(int[] piece) {
        int[] box = box(piece);
        District district = plan.districtAt(x(piece[piece.length / 2]), z(piece[piece.length / 2]));
        int area = piece.length * CELL * CELL;
        double wanted = switch (district) {
            case OLD_CORE -> 150;
            case DOWNTOWN -> 620;
            case INDUSTRIAL -> 1500;
            case SUBURB -> 400;
            case MAIN_STREET -> 190;
            case FARMLAND -> 1900;
            default -> 330;
        } * rand.between(0.8, 1.7);
        int width = box[2] - box[0] + 1;
        int depth = box[3] - box[1] + 1;
        boolean lanky = Math.max(width, depth) > Math.min(width, depth) * 3 && area > 90;
        if (area <= wanted && !lanky || Math.max(width, depth) < 5 || lots.size() > MAX_LOTS - 64) {
            settle(piece, district);
            return;
        }
        boolean alongX = width >= depth;
        int cut = (alongX ? box[0] : box[1]) + (int) ((alongX ? width : depth) * rand.between(0.38, 0.62));
        int[] low = Arrays.stream(piece).filter(i -> (alongX ? i % size : i / size) < cut).toArray();
        int[] high = Arrays.stream(piece).filter(i -> (alongX ? i % size : i / size) >= cut).toArray();
        if (low.length == 0 || high.length == 0) {
            settle(piece, district);
            return;
        }
        split(low);
        split(high);
    }

    /** Decides what a finished lot was used for. */
    private void settle(int[] lot, District district) {
        int area = lot.length * CELL * CELL;
        if (district == District.FARMLAND && area > 150) {
            claim(lot, Use.FIELD, district, 0, -1);
            return;
        }
        if (area < 48 || !hasFrontage(lot)) {
            claim(lot, Use.YARD, district, 0, -1);
            return;
        }
        double roll = rand.nextDouble();
        Use use = switch (district) {
            case OLD_CORE -> roll < 0.7 ? Use.ROW_HOUSE : roll < 0.96 ? Use.SHOP : Use.YARD;
            case DOWNTOWN -> roll < 0.66 ? Use.OFFICES : roll < 0.84 ? Use.SHOP : roll < 0.97 ? Use.APARTMENTS : Use.YARD;
            case INDUSTRIAL -> roll < 0.78 ? Use.WAREHOUSE : Use.YARD;
            case SUBURB -> roll < 0.93 ? Use.HOUSE : Use.YARD;
            case MAIN_STREET -> roll < 0.62 ? Use.SHOP : roll < 0.88 ? Use.ROW_HOUSE : Use.YARD;
            case FARMLAND -> Use.YARD;
            default -> roll < 0.52 ? Use.APARTMENTS : roll < 0.8 ? Use.ROW_HOUSE : roll < 0.95 ? Use.SHOP : Use.YARD;
        };
        double density = plan.densityAt(x(lot[lot.length / 2]), z(lot[lot.length / 2]));
        double luck = rand.between(0.65, 1.4);
        int storeys = switch (use) {
            case HOUSE -> rand.chance(0.35) ? 1 : 2;
            case ROW_HOUSE -> 2 + rand.nextInt(plan.city().isTown() ? 1 : 3);
            case SHOP -> plan.city().isTown() ? 1 + rand.nextInt(2) : 1 + (int) (density * 6 * luck);
            case APARTMENTS -> 2 + (int) (density * 13 * luck);
            // Small plots cannot carry tall towers
            case OFFICES -> 3 + (int) (Math.pow(density, 1.6) * 27 * luck * Math.min(1, area / 420.0));
            case WAREHOUSE -> 1 + rand.nextInt(3);
            default -> 0;
        };
        claim(lot, use, district, storeys, -1);
    }

    /** As many storeys as fit under the rock. Those that have to be cut differ a little, so that roofs do not line up. */
    private int fit(int storeys, Use use, int[] box, int ground) {
        if (cavern == null || storeys == 0 || use == Use.LANDMARK) {
            return storeys;
        }
        int minX = plan.minX() + box[0] * CELL;
        int minZ = plan.minZ() + box[1] * CELL;
        int room = cavern.headroom(minX, minZ, plan.minX() + (box[2] + 1) * CELL, plan.minZ() + (box[3] + 1) * CELL) - ground;
        // A shop is a block higher, and roofs take up to six
        int most = Math.max(1, (room - 9) / (use == Use.WAREHOUSE ? 6 : 4));
        return storeys <= most ? storeys : Math.max(1, most - Math.floorMod(minX * 7 + minZ * 13, 4));
    }

    private boolean hasFrontage(int[] lot) {
        for (int i : lot) {
            int cx = i % size;
            int cz = i / size;
            for (int d = 1; d <= 2; d++) {
                if (cx >= d && cells[i - d] < 0 || cx < size - d && cells[i + d] < 0
                        || cz >= d && cells[i - d * size] < 0 || cz < size - d && cells[i + d * size] < 0) {
                    return true;
                }
            }
        }
        return false;
    }

    private void claim(int[] lot, Use use, District district, int storeys, int landmark) {
        if (lots.size() >= MAX_LOTS) {
            return;
        }
        int[] box = box(lot);
        double total = 0;
        short id = (short) (lots.size() + 1);
        for (int i : lot) {
            cells[i] = id;
            total += plan.heightAt(x(i), z(i));
        }
        if (storeys > 0 && use != Use.LANDMARK) {
            storeys = build(lot, use, storeys, box, id);
            use = storeys == 0 ? Use.YARD : use;
        }
        int ground = (int) Math.round(total / lot.length);
        lots.add(new Lot(use, district, plan.minX() + box[0] * CELL, plan.minZ() + box[1] * CELL,
                plan.minX() + (box[2] + 1) * CELL - 1, plan.minZ() + (box[3] + 1) * CELL - 1, lot.length * CELL * CELL,
                fit(storeys, use, box, ground), ground, landmark));
    }

    /** Marks the part of a lot that its building covers. Returns how many storeys it can carry, 0 if there is no room for one with anything inside. */
    private int build(int[] lot, Use use, int storeys, int[] box, short id) {
        int gap = switch (use) {
            case HOUSE -> 2;
            case WAREHOUSE -> 1;
            default -> 0;
        };
        int[] inner = Arrays.stream(lot).filter(i -> isInner(i, gap, id)).toArray();
        if (use == Use.HOUSE && inner.length > 0) {
            // Houses are plain rectangles with a garden around them
            int maxWidth = 4 + rand.nextInt(4);
            int maxDepth = 4 + rand.nextInt(3);
            int[] house = largest(inner, box, maxWidth, maxDepth, gap, id);
            if (house == null) {
                house = largest(lot, box, maxWidth, maxDepth, 1, id);
            }
            if (house == null) {
                return 0;
            }
            for (int cz = house[1]; cz <= house[3]; cz++) {
                for (int cx = house[0]; cx <= house[2]; cx++) {
                    built[cx + cz * size] = true;
                }
            }
            return storeys;
        }
        // Landmarks leave strips of land around them. Whatever is too narrow for rooms becomes part of the yard
        int most = LEAST_SIDE;
        while (most < LEAST_SIDE + TALLEST.length && storeys > TALLEST[most - LEAST_SIDE]) {
            most++;
        }
        for (int side = Math.max(most, LEAST_SIDE + 1); side >= LEAST_SIDE; side--) {
            int[] covered = solid(inner.length == 0 ? lot : inner, side, inner.length == 0 ? 0 : gap, id);
            if (covered.length > 0) {
                for (int i : covered) {
                    built[i] = true;
                }
                return side - LEAST_SIDE < TALLEST.length ? Math.min(storeys, TALLEST[side - LEAST_SIDE]) : storeys;
            }
        }
        return 0;
    }

    /** The largest connected part of some land that is nowhere narrower than this. */
    private int[] solid(int[] land, int side, int gap, short id) {
        Set<Integer> wide = new LinkedHashSet<>();
        for (int i : land) {
            int cx = i % size;
            int cz = i / size;
            if (rowFits(cx, cx + side - 1, cz, cz + side - 1, gap, id)) {
                for (int n = 0; n < side * side; n++) {
                    wide.add(i + n % side + n / side * size);
                }
            }
        }
        List<Integer> best = List.of();
        while (!wide.isEmpty()) {
            List<Integer> part = new ArrayList<>();
            part.add(wide.iterator().next());
            wide.remove(part.getFirst());
            for (int n = 0; n < part.size(); n++) {
                for (int step : new int[]{-1, 1, -size, size}) {
                    if (wide.remove(part.get(n) + step)) {
                        part.add(part.get(n) + step);
                    }
                }
            }
            best = part.size() > best.size() ? part : best;
        }
        return toArray(best);
    }

    /** The largest rectangle that keeps this far from the edge of the lot, close to the middle if there are several. Null if all are too narrow. */
    private int[] largest(int[] starts, int[] box, int maxWidth, int maxDepth, int gap, short id) {
        int[] best = null;
        double bestScore = 0;
        for (int i : starts) {
            if (!isInner(i, gap, id)) {
                continue;
            }
            int[] found = grow(i, maxWidth, maxDepth, gap, id);
            int width = found[2] - found[0] + 1;
            int depth = found[3] - found[1] + 1;
            double off = Math.abs(found[0] + found[2] - box[0] - box[2]) + Math.abs(found[1] + found[3] - box[1] - box[3]);
            double score = width * depth - off * 0.05;
            if (Math.min(width, depth) >= LEAST_SIDE && (best == null || score > bestScore)) {
                bestScore = score;
                best = found;
            }
        }
        return best;
    }

    /** Pushes each side outwards in turn for as long as there is room. */
    private int[] grow(int start, int maxWidth, int maxDepth, int gap, short id) {
        int x0 = start % size;
        int x1 = x0;
        int z0 = start / size;
        int z1 = z0;
        boolean grew = true;
        while (grew) {
            grew = false;
            if (x1 - x0 + 1 < maxWidth && rowFits(x0 - 1, x0 - 1, z0, z1, gap, id)) {
                x0--;
                grew = true;
            }
            if (z1 - z0 + 1 < maxDepth && rowFits(x0, x1, z0 - 1, z0 - 1, gap, id)) {
                z0--;
                grew = true;
            }
            if (x1 - x0 + 1 < maxWidth && rowFits(x1 + 1, x1 + 1, z0, z1, gap, id)) {
                x1++;
                grew = true;
            }
            if (z1 - z0 + 1 < maxDepth && rowFits(x0, x1, z1 + 1, z1 + 1, gap, id)) {
                z1++;
                grew = true;
            }
        }
        return new int[]{x0, z0, x1, z1};
    }

    private boolean rowFits(int x0, int x1, int z0, int z1, int gap, short id) {
        for (int cz = z0; cz <= z1; cz++) {
            for (int cx = x0; cx <= x1; cx++) {
                if (cx < 0 || cz < 0 || cx >= size || cz >= size || !isInner(cx + cz * size, gap, id)) {
                    return false;
                }
            }
        }
        return true;
    }

    /** True if the cell and everything within the gap belong to the lot. */
    private boolean isInner(int i, int gap, short id) {
        int cx = i % size;
        int cz = i / size;
        if (cells[i] != id || cx < gap || cz < gap || cx >= size - gap || cz >= size - gap) {
            return false;
        }
        for (int d = 1; d <= gap; d++) {
            if (cells[i - d] != id || cells[i + d] != id || cells[i - d * size] != id || cells[i + d * size] != id) {
                return false;
            }
        }
        return true;
    }

    /** Some cities had one tower that made no sense at all. */
    private void raiseTower() {
        if (!plan.city().identity().quirk().id().equals("one_tall_tower")) {
            return;
        }
        int best = -1;
        for (int i = 0; i < lots.size(); i++) {
            Lot lot = lots.get(i);
            boolean tall = lot.use() == Use.OFFICES || lot.use() == Use.APARTMENTS;
            if (tall && lot.area() > 350 && (best < 0 || lot.storeys() > lots.get(best).storeys())) {
                best = i;
            }
        }
        if (best >= 0) {
            Lot lot = lots.get(best);
            lots.set(best, new Lot(Use.OFFICES, lot.district(), lot.minX(), lot.minZ(), lot.maxX(), lot.maxZ(), lot.area(),
                    cavern == null ? 46 : highest(lot), lot.ground(), lot.landmark()));
        }
    }

    /** Storeys of a tower that nearly touches the roof of the cavern. */
    private int highest(Lot lot) {
        return Math.max(lot.storeys(), (cavern.headroom(lot.minX(), lot.minZ(), lot.maxX(), lot.maxZ()) - lot.ground() - 7) / 4);
    }

    private int[] box(int[] piece) {
        int[] box = {Integer.MAX_VALUE, Integer.MAX_VALUE, 0, 0};
        for (int i : piece) {
            box[0] = Math.min(box[0], i % size);
            box[1] = Math.min(box[1], i / size);
            box[2] = Math.max(box[2], i % size);
            box[3] = Math.max(box[3], i / size);
        }
        return box;
    }

    private static int[] toArray(List<Integer> list) {
        return list.stream().mapToInt(Integer::intValue).toArray();
    }

    private int clamp(int cell) {
        return Math.max(0, Math.min(size - 1, cell));
    }

    private int x(int i) {
        return plan.minX() + i % size * CELL + 1;
    }

    private int z(int i) {
        return plan.minZ() + i / size * CELL + 1;
    }
}
