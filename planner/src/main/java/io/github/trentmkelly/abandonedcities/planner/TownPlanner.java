package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.CityPlan.District;
import io.github.trentmkelly.abandonedcities.planner.CityPlan.Landmark;
import io.github.trentmkelly.abandonedcities.planner.Street.Kind;
import io.github.trentmkelly.abandonedcities.planner.Street.Vec;

import java.util.ArrayList;
import java.util.List;

/** Lays out a town: one main street, a few side streets with houses, something worth stopping for, and fields behind it. */
final class TownPlanner {

    /** What {@link #plan} finds. The lots still have to be divided. */
    record Draft(CityPlan plan, List<Street> streets) {
    }

    private static final int CELL = CityPlan.CELL;
    private static final int STRIDE = 8;
    /** The most a street climbs in one stride, in blocks. */
    private static final double STEEPEST = 2.6;
    private static final int HOUSES = 34;
    private static final int SHOPS = 26;
    /** Nothing but its own road comes this close to a highway. */
    private static final int ROADSIDE = 24;
    private static final int VERGE = 4;

    private final Terrain terrain;
    private final Catalog catalog;
    private final Town town;
    private final List<Street> passing;
    private final Rand rand;
    private final Trait trade;
    private final List<Street> streets = new ArrayList<>();
    private final List<Landmark> landmarks = new ArrayList<>();

    /** @param passing  highways in the area, and the town's own road */
    TownPlanner(long seed, Terrain terrain, Catalog catalog, Town town, List<Street> passing) {
        this.terrain = terrain;
        this.catalog = catalog;
        this.town = town;
        this.passing = passing;
        this.rand = Rand.at(seed, "town_plan", town.place().cellX(), town.place().cellZ());
        this.trade = town.place().identity().purpose();
    }

    /** How far a street can go in a direction before water or a cliff stops it, at most {@code length}. */
    static int walk(Terrain terrain, double x, double z, double dirX, double dirZ, double length) {
        double before = terrain.height((int) x, (int) z);
        int far = 0;
        for (int d = STRIDE; d <= length; d += STRIDE) {
            double height = terrain.height((int) (x + dirX * d), (int) (z + dirZ * d));
            if (height < terrain.seaLevel() + 1 || Math.abs(height - before) > STEEPEST) {
                break;
            }
            before = height;
            far = d;
        }
        return far;
    }

    Draft plan() {
        layStreets();
        int size = 2 * (town.reach() / CELL) + 1;
        int minX = town.x() - size / 2 * CELL - CELL / 2;
        int minZ = town.z() - size / 2 * CELL - CELL / 2;
        double[] heights = new double[size * size];
        for (int i = 0; i < heights.length; i++) {
            heights[i] = terrain.height(minX + i % size * CELL + CELL / 2, minZ + i / size * CELL + CELL / 2);
        }
        placeLandmarks();
        District[] districts = new District[size * size];
        float[] density = new float[size * size];
        Noise ragged = new Noise(rand.nextLong());
        for (int i = 0; i < districts.length; i++) {
            double x = minX + i % size * CELL + CELL / 2.0;
            double z = minZ + i / size * CELL + CELL / 2.0;
            districts[i] = district(x, z, heights[i], ragged);
            density[i] = districts[i] == District.MAIN_STREET ? 0.15f : 0.05f;
        }
        return new Draft(new CityPlan(town.place(), minX, minZ, size, districts, density, heights, terrain.seaLevel(), landmarks), List.copyOf(streets));
    }

    private void layStreets() {
        Town.Access access = town.access();
        double alongX = access.dirX();
        double alongZ = access.dirZ();
        int back = walk(terrain, town.x(), town.z(), -alongX, -alongZ, town.radius() * rand.between(0.7, 1));
        streets.add(new Street(Kind.STREET, List.of(new Vec(town.gateX(), town.gateZ()), new Vec(town.x(), town.z()),
                new Vec(town.x() - alongX * back, town.z() - alongZ * back))));

        boolean strip = trade.value("strip", 0) > 0;
        double[] ends = new double[2];
        for (double at = -back + rand.between(6, 22); at < access.gate() - 18; at += rand.between(42, 62)) {
            double x = town.x() + alongX * at;
            double z = town.z() + alongZ * at;
            boolean central = Math.abs(at) < 32;
            for (int side = -1; side <= 1; side += 2) {
                // Longest in the middle, so that the outline is round
                double shape = Math.sqrt(Math.max(0.1, 1 - at * at / (town.radius() * (double) town.radius() * 1.2)));
                double wanted = town.radius() * rand.between(0.45, 0.9) * shape * (strip ? 0.5 : 1);
                boolean skipped = rand.chance(strip ? 0.4 : 0.15);
                double length = walk(terrain, x, z, -alongZ * side, alongX * side, wanted);
                while (length > 0 && distance(passing, x - alongZ * side * length, z + alongX * side * length) < ROADSIDE + 8) {
                    length -= STRIDE;
                }
                if (length >= 26 && !skipped) {
                    streets.add(new Street(central ? Kind.STREET : Kind.LANE, List.of(new Vec(x, z),
                            new Vec(x - alongZ * side * length, z + alongX * side * length))));
                    ends[(side + 1) / 2] = Math.max(ends[(side + 1) / 2], length);
                }
            }
        }
        // A back lane that joins the side streets
        for (int side = -1; side <= 1; side += 2) {
            double away = rand.between(44, 58);
            if (town.radius() < 75 || ends[(side + 1) / 2] < away + 6 || !rand.chance(0.6)) {
                continue;
            }
            double from = Double.POSITIVE_INFINITY;
            double to = Double.NEGATIVE_INFINITY;
            for (Street street : streets.subList(1, streets.size())) {
                Vec start = street.points().getFirst();
                Vec end = street.points().getLast();
                double reach = (end.x() - start.x()) * -alongZ * side + (end.z() - start.z()) * alongX * side;
                if (reach >= away) {
                    double at = (start.x() - town.x()) * alongX + (start.z() - town.z()) * alongZ;
                    from = Math.min(from, at);
                    to = Math.max(to, at);
                }
            }
            double x = town.x() - alongZ * side * away + alongX * from;
            double z = town.z() + alongX * side * away + alongZ * from;
            if (to - from > 30 && walk(terrain, x, z, alongX, alongZ, to - from) + STRIDE > to - from) {
                streets.add(new Street(Kind.LANE, List.of(new Vec(x, z), new Vec(x + alongX * (to - from), z + alongZ * (to - from)))));
            }
        }
    }

    private District district(double x, double z, double height, Noise ragged) {
        if (height < terrain.seaLevel() + 1 || distance(passing.stream().filter(road -> road.kind() == Kind.HIGHWAY).toList(), x, z) < ROADSIDE) {
            return District.NONE;
        }
        double slope = Math.max(Math.abs(terrain.height((int) x + CELL, (int) z) - height), Math.abs(terrain.height((int) x, (int) z + CELL) - height)) / CELL;
        double street = distance(streets, x, z);
        for (Landmark landmark : landmarks) {
            double half = landmark.type().size() / 2.0 + CELL;
            if (Math.abs(landmark.x() - x) < half && Math.abs(landmark.z() - z) < half) {
                return street < HOUSES ? District.SUBURB : District.FARMLAND;
            }
        }
        if (street < HOUSES) {
            double fromMiddle = Math.hypot(x - town.x(), z - town.z());
            return slope > 0.6 ? District.NONE
                    : distance(streets.subList(0, 1), x, z) < SHOPS && fromMiddle < town.radius() * 0.62 ? District.MAIN_STREET : District.SUBURB;
        }
        double fields = town.radius() * trade.value("fields", 0.5) * (0.75 + ragged.fractal(x / 90, z / 90, 2) * 0.9);
        return street < HOUSES + fields && slope < 0.22 ? District.FARMLAND : District.NONE;
    }

    // ---- Specialty buildings

    /** At most one that the town is known for, and perhaps some that any town could have. */
    private void placeLandmarks() {
        List<String> traits = new ArrayList<>(town.place().identity().ids());
        traits.add(town.access().highway() == null || distance(passing, town.x(), town.z()) > town.radius() + 260 ? "remote" : "roadside");
        List<LandmarkType> open = new ArrayList<>(catalog.townLandmarks().stream().filter(type -> type.tier() != LandmarkType.Tier.CIVIC).toList());
        while (!open.isEmpty()) {
            double total = open.stream().mapToDouble(type -> Trait.weightFor(type.chance(), type.favours(), traits)).sum();
            double roll = rand.nextDouble() * total;
            LandmarkType choice = null;
            for (LandmarkType type : open) {
                double weight = Trait.weightFor(type.chance(), type.favours(), traits);
                if (weight > 0) {
                    choice = type;
                    roll -= weight;
                    if (roll < 0) {
                        break;
                    }
                }
            }
            // If there is no room for the first choice, the town was known for something smaller
            if (choice == null || place(choice)) {
                break;
            }
            open.remove(choice);
        }
        for (LandmarkType type : catalog.townLandmarks()) {
            double chance = Trait.weightFor(type.chance(), type.favours(), traits);
            int most = type.perRadius() == 0 ? 1 : 1 + town.radius() / type.perRadius();
            for (int n = 0; n < most && type.tier() == LandmarkType.Tier.CIVIC && rand.chance(chance); n++) {
                if (!place(type)) {
                    break;
                }
            }
        }
    }

    private boolean place(LandmarkType type) {
        double best = 0;
        Landmark choice = null;
        int reach = town.radius() + 24;
        for (int x = town.x() - reach; x <= town.x() + reach; x += 6) {
            for (int z = town.z() - reach; z <= town.z() + reach; z += 6) {
                double score = appeal(type, x, z) * (0.75 + rand.nextDouble() * 0.5);
                if (score > best && fits(type, x, z)) {
                    best = score;
                    choice = new Landmark(type, x, z);
                }
            }
        }
        if (choice != null) {
            landmarks.add(choice);
        }
        return choice != null;
    }

    private double appeal(LandmarkType type, int x, int z) {
        double half = type.size() / 2.0;
        double toStreet = distance(streets, x, z) - half;
        double toMain = distance(streets.subList(0, 1), x, z) - half;
        double fromMiddle = Math.hypot(x - town.x(), z - town.z()) / town.radius();
        boolean farm = type.id().equals("farmstead");
        // Everything but farms wants a street in front of it
        double frontage = toStreet > 14 ? 0 : 1 - Math.max(0, toStreet - 5) / 20;
        return switch (type.siting()) {
            case CENTRE -> toMain > 14 ? 0 : frontage * (1.3 - fromMiddle);
            case GATE -> toMain > 16 ? 0 : frontage * (2 - Math.hypot(x - town.gateX(), z - town.gateZ()) / town.radius());
            case WATERFRONT -> frontage * waterNear(x, z, half);
            case HILLTOP -> frontage * Math.max(0.05, 1 + (terrain.height(x, z) - terrain.height(town.x(), town.z())) / 10);
            case EDGE -> farm ? toStreet < HOUSES || toStreet > HOUSES + 45 ? 0 : 1 : frontage * (0.3 + fromMiddle);
            default -> frontage;
        };
    }

    private double waterNear(int x, int z, double half) {
        double score = 0.05;
        for (int i = 0; i < 12; i++) {
            double angle = Math.PI * 2 * i / 12;
            for (int far = 16; far <= 64; far += 24) {
                if (terrain.isWater((int) (x + Math.cos(angle) * (half + far)), (int) (z + Math.sin(angle) * (half + far)))) {
                    score += 1.0 / far;
                }
            }
        }
        return score;
    }

    /** True if the plot is fairly level and dry, and touches no street, road or other plot. */
    private boolean fits(LandmarkType type, int x, int z) {
        double half = type.size() / 2.0;
        for (Landmark other : landmarks) {
            double gap = (other.type().size() + type.size()) / 2.0 + 2 * VERGE + 2;
            if (Math.max(Math.abs(other.x() - x), Math.abs(other.z() - z)) < gap) {
                return false;
            }
        }
        for (Street street : streets) {
            if (gap(street, x, z, half) < street.kind().width / 2.0 + street.kind().pavement + 1) {
                return false;
            }
        }
        for (Street road : passing) {
            if (gap(road, x, z, half) < (road.kind() == Kind.HIGHWAY ? 14 : 8)) {
                return false;
            }
        }
        double low = Double.POSITIVE_INFINITY;
        double high = Double.NEGATIVE_INFINITY;
        for (int i = 0; i < 16; i++) {
            double height = terrain.height((int) (x - half + type.size() * (i % 4) / 3.0), (int) (z - half + type.size() * (i / 4) / 3.0));
            low = Math.min(low, height);
            high = Math.max(high, height);
        }
        return low >= terrain.seaLevel() + 1 && high - low < 3.5 + type.size() * 0.09;
    }

    /** Distance from a line to the edge of a square plot, 0 if it runs across. */
    private static double gap(Street street, int x, int z, double half) {
        double least = Double.POSITIVE_INFINITY;
        for (int i = 1; i < street.points().size(); i++) {
            Vec a = street.points().get(i - 1);
            Vec b = street.points().get(i);
            if (Math.min(a.x(), b.x()) > x + half + 40 || Math.max(a.x(), b.x()) < x - half - 40
                    || Math.min(a.z(), b.z()) > z + half + 40 || Math.max(a.z(), b.z()) < z - half - 40) {
                continue;
            }
            int steps = (int) Math.ceil(a.distanceTo(b) / 3);
            for (int s = 0; s <= steps; s++) {
                double px = a.x() + (b.x() - a.x()) * s / Math.max(1, steps);
                double pz = a.z() + (b.z() - a.z()) * s / Math.max(1, steps);
                least = Math.min(least, Math.hypot(Math.max(0, Math.abs(px - x) - half), Math.max(0, Math.abs(pz - z) - half)));
            }
        }
        return least;
    }

    static double distance(List<Street> streets, double x, double z) {
        double least = 1e9;
        for (Street street : streets) {
            for (int i = 1; i < street.points().size(); i++) {
                Vec a = street.points().get(i - 1);
                Vec b = street.points().get(i);
                double dx = b.x() - a.x();
                double dz = b.z() - a.z();
                double t = Math.max(0, Math.min(1, ((x - a.x()) * dx + (z - a.z()) * dz) / Math.max(1e-6, dx * dx + dz * dz)));
                least = Math.min(least, Math.hypot(a.x() + dx * t - x, a.z() + dz * t - z));
            }
        }
        return least;
    }
}
