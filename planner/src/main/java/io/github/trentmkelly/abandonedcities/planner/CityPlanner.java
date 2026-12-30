package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.CityPlan.District;
import io.github.trentmkelly.abandonedcities.planner.CityPlan.Landmark;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.PriorityQueue;

/** Grows a city outwards from its centre, then divides it into districts and finds room for its landmarks. */
final class CityPlanner {

    private static final int CELL = CityPlan.CELL;
    /** How far a highway and its pavements reach to each side of its middle, and a little more. */
    private static final int ROADSIDE = 11;
    private static final int MAX_WONDERS = 2;
    /** Cheapest ground to spread over. A city can never reach further than its radius divided by this. */
    private static final double MIN_PRICE = 100.0 / CityPlan.REACH_PERCENT;

    /** In cells. */
    private static final int SMALLEST_DOWNTOWN = 12;

    private final long seed;
    private final Terrain terrain;
    private final Catalog catalog;

    CityPlanner(long seed, Terrain terrain, Catalog catalog) {
        this.seed = seed;
        this.terrain = terrain;
        this.catalog = catalog;
    }

    CityPlan plan(City city, List<Highway> highways) {
        Layout layout = new Layout(city, highways);
        layout.grow();
        layout.divide();
        layout.placeLandmarks();
        return new CityPlan(city, layout.minX, layout.minZ, layout.size, layout.districts, layout.density,
                layout.heights, terrain.seaLevel(), layout.landmarks);
    }

    private final class Layout {

        final City city;
        final Rand rand;
        final int size;
        final int minX;
        final int minZ;
        final double[] heights;
        /** Effort of getting here from the centre, as a share of the city's reach. Above 1 is outside. */
        final double[] effort;
        final District[] districts;
        final float[] density;
        final List<Landmark> landmarks = new ArrayList<>();
        /** Cells a highway runs through. */
        final boolean[] paved;
        /** Where highways enter the city. */
        final List<int[]> gates = new ArrayList<>();

        Layout(City city, List<Highway> highways) {
            this.city = city;
            this.rand = Rand.at(seed, "city_plan", city.cellX(), city.cellZ());
            this.size = 2 * (city.radius() * CityPlan.REACH_PERCENT / 100 / CELL) + 1;
            this.minX = city.x() - size / 2 * CELL - CELL / 2;
            this.minZ = city.z() - size / 2 * CELL - CELL / 2;
            this.heights = new double[size * size];
            this.effort = new double[size * size];
            this.districts = new District[size * size];
            this.density = new float[size * size];
            this.paved = new boolean[size * size];
            for (int i = 0; i < heights.length; i++) {
                heights[i] = terrain.height(x(i), z(i));
            }
            for (Highway highway : highways) {
                List<Road.Point> points = highway.road().points();
                List<Road.Point> outward = highway.from().equals(city) ? points : points.reversed();
                for (int i = 1; i < points.size(); i++) {
                    Road.Point a = points.get(i - 1);
                    Road.Point b = points.get(i);
                    for (int t = 0; t < 4; t++) {
                        pave(a.x() + (b.x() - a.x()) * t / 4, a.z() + (b.z() - a.z()) * t / 4);
                    }
                }
                for (Road.Point point : outward) {
                    if (Math.hypot((double) point.x() - city.x(), (double) point.z() - city.z()) > city.radius() * 0.7) {
                        gates.add(new int[]{point.x(), point.z()});
                        break;
                    }
                }
            }
        }

        /** Spreads over easy ground first, so the outline follows valleys and shores instead of being a circle. */
        void grow() {
            Noise whim = new Noise(rand.nextLong());
            Arrays.fill(effort, Double.POSITIVE_INFINITY);
            int centre = size / 2 + size / 2 * size;
            effort[centre] = 0;
            record Step(int cell, double effort) { }
            PriorityQueue<Step> open = new PriorityQueue<>((a, b) ->
                    a.effort != b.effort ? Double.compare(a.effort, b.effort) : Integer.compare(a.cell, b.cell));
            open.add(new Step(centre, 0));
            while (!open.isEmpty()) {
                Step step = open.poll();
                if (step.effort > effort[step.cell] || step.effort > 1) {
                    continue;
                }
                int cx = step.cell % size;
                int cz = step.cell / size;
                for (int dx = -1; dx <= 1; dx++) {
                    for (int dz = -1; dz <= 1; dz++) {
                        int nx = cx + dx;
                        int nz = cz + dz;
                        if (dx == 0 && dz == 0 || nx < 0 || nz < 0 || nx >= size || nz >= size) {
                            continue;
                        }
                        int next = nx + nz * size;
                        double length = Math.hypot(dx, dz) * CELL;
                        double grade = Math.abs(heights[next] - heights[step.cell]) / length;
                        double price = 0.85 + 0.45 * whim.fractal(x(next) / 260.0, z(next) / 260.0, 2) + grade * grade * 14;
                        if (water(next)) {
                            price = 3.2;
                        }
                        double total = step.effort + length * Math.max(MIN_PRICE, price) / city.radius();
                        if (total < effort[next]) {
                            effort[next] = total;
                            open.add(new Step(next, total));
                        }
                    }
                }
            }
        }

        void divide() {
            Trait fortune = city.identity().fortune();
            double oldCore = fortune.value("old_core", 0.24);
            double downtown = fortune.value("downtown", 1);
            double reach = 0.62 + 0.38 * fortune.value("suburbs", 1);

            // Offices went up beside the old town rather than on top of it
            double angle = gates.isEmpty() ? rand.between(0, Math.PI * 2) : angleTo(gates.get(rand.nextInt(gates.size())));
            double offset = city.radius() * (oldCore * 0.8 + 0.08);
            double towersX = city.x() + Math.cos(angle) * offset;
            double towersZ = city.z() + Math.sin(angle) * offset;
            double towersRadius = city.radius() * 0.24 * downtown;

            double works = industryAngle(angle);
            boolean heavy = List.of("industrial", "port", "mining", "rail_hub").contains(city.identity().purpose().id());
            double worksWidth = heavy ? 0.7 : 0.4;
            Noise ragged = new Noise(rand.nextLong());

            for (int i = 0; i < districts.length; i++) {
                districts[i] = District.NONE;
                if (water(i) || effort[i] > reach || tooSteep(i)) {
                    continue;
                }
                double fromTowers = Math.hypot(x(i) - towersX, z(i) - towersZ) / Math.max(1, towersRadius);
                double turn = Math.abs(Math.IEEEremainder(Math.atan2(z(i) - city.z(), x(i) - city.x()) - works, Math.PI * 2));
                if (effort[i] < oldCore) {
                    districts[i] = District.OLD_CORE;
                } else if (fromTowers < 1) {
                    districts[i] = District.DOWNTOWN;
                } else if (turn < worksWidth + ragged.fractal(x(i) / 190.0, z(i) / 190.0, 3) * 0.32 && effort[i] > 0.42) {
                    districts[i] = District.INDUSTRIAL;
                } else {
                    districts[i] = effort[i] < 0.62 ? District.INNER : District.SUBURB;
                }
                double land = Math.pow(1 - effort[i], 1.4) * 0.5;
                double towers = Math.exp(-fromTowers * fromTowers * 1.1) * 0.65 * Math.min(1.1, downtown);
                double limit = switch (districts[i]) {
                    case OLD_CORE -> 0.5;
                    case INDUSTRIAL -> 0.3;
                    case SUBURB -> 0.2;
                    default -> 1;
                };
                density[i] = (float) Math.max(0.05, Math.min(limit, land + towers));
            }
            // A few cells of leftover downtown are just a busy corner
            if (Arrays.stream(districts).filter(d -> d == District.DOWNTOWN).count() < SMALLEST_DOWNTOWN) {
                Arrays.setAll(districts, i -> districts[i] == District.DOWNTOWN ? District.INNER : districts[i]);
            }
        }

        /** Industry wants the water if there is any, and otherwise a highway, but not next to the towers. */
        private double industryAngle(double towersAngle) {
            double best = towersAngle + Math.PI;
            double bestScore = Double.NEGATIVE_INFINITY;
            for (int i = 0; i < 16; i++) {
                double angle = Math.PI * 2 * i / 16;
                int px = (int) (city.x() + Math.cos(angle) * city.radius() * 0.7);
                int pz = (int) (city.z() + Math.sin(angle) * city.radius() * 0.7);
                double score = rand.between(0, 0.4)
                        + Math.min(1, Math.abs(Math.IEEEremainder(angle - towersAngle, Math.PI * 2)))
                        - slopeAt(px, pz) * 4
                        - (terrain.isWater(px, pz) ? 1 : 0);
                for (double side : new double[]{-0.45, 0.45}) {
                    if (terrain.isWater((int) (city.x() + Math.cos(angle + side) * city.radius() * 0.8),
                            (int) (city.z() + Math.sin(angle + side) * city.radius() * 0.8))) {
                        score += 0.7;
                        break;
                    }
                }
                for (int[] gate : gates) {
                    if (Math.abs(Math.IEEEremainder(angle - angleTo(gate), Math.PI * 2)) < 0.3) {
                        score += 0.4;
                        break;
                    }
                }
                if (score > bestScore) {
                    bestScore = score;
                    best = angle;
                }
            }
            return best;
        }

        /** Marks every cell that a highway through this point takes something of. */
        private void pave(int x, int z) {
            for (int dx = -ROADSIDE; dx <= ROADSIDE; dx += ROADSIDE) {
                for (int dz = -ROADSIDE; dz <= ROADSIDE; dz += ROADSIDE) {
                    int cx = Math.floorDiv(x + dx - minX, CELL);
                    int cz = Math.floorDiv(z + dz - minZ, CELL);
                    if (cx >= 0 && cz >= 0 && cx < size && cz < size) {
                        paved[cx + cz * size] = true;
                    }
                }
            }
        }

        void placeLandmarks() {
            List<String> traits = city.identity().ids();
            int wonders = 0;
            // Rolling for each type separately keeps one type's luck from changing another's. Wonders start at a
            // different place in the list each time, so the cap does not favour the first ones.
            List<LandmarkType> types = new ArrayList<>(catalog.landmarks());
            Collections.rotate(types, rand.nextInt(types.size()));
            types.sort((a, b) -> Integer.compare(b.size(), a.size()));
            for (LandmarkType type : types) {
                if (city.radius() < type.minRadius() || !city.site().fits(type.requires())) {
                    continue;
                }
                Rand luck = Rand.at(seed, "landmark/" + type.id(), city.cellX(), city.cellZ());
                double chance = Trait.weightFor(type.chance(), type.favours(), traits);
                int most = type.perRadius() == 0 ? 1 : 1 + city.radius() / type.perRadius();
                for (int n = 0; n < most && luck.chance(chance); n++) {
                    if (type.tier() == LandmarkType.Tier.WONDER && wonders >= MAX_WONDERS) {
                        break;
                    }
                    Landmark landmark = site(type, luck);
                    if (landmark == null) {
                        break;
                    }
                    landmarks.add(landmark);
                    if (type.tier() == LandmarkType.Tier.WONDER) {
                        wonders++;
                    }
                }
            }
        }

        /** The best free plot for the building, or null if the city has nowhere suitable. */
        private Landmark site(LandmarkType type, Rand luck) {
            double bestScore = 0;
            int best = -1;
            for (int i = 0; i < districts.length; i++) {
                double taste = luck.nextDouble();
                if (districts[i] == District.NONE) {
                    continue;
                }
                double score = appeal(type, i);
                if (score <= 0) {
                    continue;
                }
                score *= 0.75 + taste * 0.5;
                if (score > bestScore) {
                    // Slopes cost points, because one end of the building will have to be dug in or propped up
                    score *= 1 - 0.4 * steepness(type, i);
                    if (score > bestScore) {
                        bestScore = score;
                        best = i;
                    }
                }
            }
            return best < 0 ? null : new Landmark(type, x(best), z(best));
        }

        private double appeal(LandmarkType type, int i) {
            District district = districts[i];
            return switch (type.siting()) {
                case CENTRE -> district == District.OLD_CORE || district == District.DOWNTOWN ? 1.2 - effort[i] : 0;
                case HILLTOP -> 1 + (heights[i] - heights[size / 2 + size / 2 * size]) / 12 - effort[i] * 0.6;
                case WATERFRONT -> waterNearby(i, type.size()) ? 1.5 - effort[i] : 0;
                case GATE -> {
                    double nearest = city.radius();
                    for (int[] gate : gates) {
                        // Just inside the gate, where the road meets the inner city
                        double gx = city.x() + (gate[0] - city.x()) * 0.5;
                        double gz = city.z() + (gate[1] - city.z()) * 0.5;
                        nearest = Math.min(nearest, Math.hypot(x(i) - gx, z(i) - gz));
                    }
                    yield gates.isEmpty() ? 1.1 - effort[i] : 1.05 - nearest / city.radius();
                }
                case INDUSTRIAL -> district == District.INDUSTRIAL ? 1 : 0;
                case NEIGHBOURHOOD -> district == District.INNER ? 1 : district == District.SUBURB ? 0.7 : 0;
                case EDGE -> district == District.OLD_CORE || district == District.DOWNTOWN ? 0 : effort[i];
            };
        }

        /** From 0 for level land to 1 for the steepest that will do. Infinite where the building cannot stand at all. */
        private double steepness(LandmarkType type, int i) {
            double half = type.size() / 2.0;
            double fromPlaza = Math.hypot(Math.max(0, Math.abs(x(i) - city.x()) - half), Math.max(0, Math.abs(z(i) - city.z()) - half));
            if (fromPlaza < StreetPlanner.PLAZA_RADIUS + Street.Kind.STREET.width / 2.0 + Street.Kind.STREET.pavement + 2) {
                return Double.POSITIVE_INFINITY;
            }
            for (Landmark other : landmarks) {
                double gap = (other.type().size() + type.size()) / 2.0 + (other.type() == type ? 220 : 24);
                if (Math.max(Math.abs(other.x() - x(i)), Math.abs(other.z() - z(i))) < gap) {
                    return Double.POSITIVE_INFINITY;
                }
            }
            double low = Double.POSITIVE_INFINITY;
            double high = Double.NEGATIVE_INFINITY;
            // Fine enough that no cell under the plot is skipped
            double step = type.size() / Math.ceil(type.size() / 12.0);
            for (double dx = -half; dx <= half; dx += step) {
                for (double dz = -half; dz <= half; dz += step) {
                    int cx = (int) Math.floor((x(i) + dx - minX) / CELL);
                    int cz = (int) Math.floor((z(i) + dz - minZ) / CELL);
                    if (cx < 0 || cz < 0 || cx >= size || cz >= size || water(cx + cz * size)
                            || paved[cx + cz * size]
                            || effort[cx + cz * size] > 1.1) {
                        return Double.POSITIVE_INFINITY;
                    }
                    low = Math.min(low, heights[cx + cz * size]);
                    high = Math.max(high, heights[cx + cz * size]);
                }
            }
            double steepness = (high - low) / (6 + type.size() * 0.14);
            return steepness < 1 ? steepness : Double.POSITIVE_INFINITY;
        }

        private boolean waterNearby(int i, int plot) {
            int reach = (plot / 2 + 40) / CELL;
            int cx = i % size;
            int cz = i / size;
            for (int dx = -reach; dx <= reach; dx++) {
                for (int dz = -reach; dz <= reach; dz++) {
                    int nx = cx + dx;
                    int nz = cz + dz;
                    if (nx >= 0 && nz >= 0 && nx < size && nz < size && water(nx + nz * size)) {
                        return true;
                    }
                }
            }
            return false;
        }

        private boolean tooSteep(int i) {
            int cx = i % size;
            int cz = i / size;
            // Reuses the heights already sampled, because asking the terrain is the slow part
            double dx = heights[Math.min(cx + 1, size - 1) + cz * size] - heights[Math.max(cx - 1, 0) + cz * size];
            double dz = heights[cx + Math.min(cz + 1, size - 1) * size] - heights[cx + Math.max(cz - 1, 0) * size];
            return Math.hypot(dx, dz) / (2 * CELL) > 0.7;
        }

        private boolean water(int i) {
            return heights[i] < terrain.seaLevel();
        }

        private double angleTo(int[] point) {
            return Math.atan2(point[1] - city.z(), point[0] - city.x());
        }

        private int x(int i) {
            return minX + i % size * CELL + CELL / 2;
        }

        private int z(int i) {
            return minZ + i / size * CELL + CELL / 2;
        }
    }

    /** Rise over run across one cell. */
    private double slopeAt(int x, int z) {
        double dx = terrain.height(x + CELL / 2, z) - terrain.height(x - CELL / 2, z);
        double dz = terrain.height(x, z + CELL / 2) - terrain.height(x, z - CELL / 2);
        return Math.hypot(dx, dz) / CELL;
    }
}
