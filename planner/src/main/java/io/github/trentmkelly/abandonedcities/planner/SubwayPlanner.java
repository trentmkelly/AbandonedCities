package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.CityPlan.District;
import io.github.trentmkelly.abandonedcities.planner.CityPlan.Landmark;
import io.github.trentmkelly.abandonedcities.planner.Street.Kind;
import io.github.trentmkelly.abandonedcities.planner.Street.Vec;
import io.github.trentmkelly.abandonedcities.planner.Subway.Line;
import io.github.trentmkelly.abandonedcities.planner.Subway.Station;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Puts stations where people wanted to go, then runs lines through the centre to join them up. */
final class SubwayPlanner {

    private static final String[][] LINES = {{"Red Line", "#d0312d"}, {"Blue Line", "#2166c4"}, {"Green Line", "#2c9a4b"},
            {"Amber Line", "#e59a1c"}};
    private static final String[][] NETHER_LINES = {{"Wrath Line", "#d0312d"}, {"Envy Line", "#2c9a4b"}};
    private static final int GAP = 210;

    private record Wish(String name, double x, double z, double demand) {
    }

    private final CityPlan plan;
    private final City city;
    private final List<Street> streets;
    private final Catalog catalog;
    private final Rand rand;

    SubwayPlanner(long seed, CityPlan plan, List<Street> streets, Catalog catalog) {
        this.plan = plan;
        this.city = plan.city();
        this.streets = streets;
        this.catalog = catalog;
        this.rand = source(seed, city);
    }

    /** Whether a city has a subway, unless there turns out to be no room for one. */
    static boolean isWanted(long seed, City city, Realm realm) {
        return isWanted(city, realm, source(seed, city));
    }

    private static Rand source(long seed, City city) {
        return Rand.at(seed, "subway", city.cellX(), city.cellZ());
    }

    private static boolean isWanted(City city, Realm realm, Rand rand) {
        double chance = switch (city.identity().fortune().id()) {
            case "boomed" -> 1;
            case "always_poor" -> 0.15;
            case "peaked_early" -> 0.5;
            default -> 0.8;
        };
        // Nether cities are smaller, but nobody down there asked what it would cost
        return city.radius() >= (realm == Realm.NETHER ? 280 : 380) && rand.chance(chance);
    }

    Subway plan() {
        if (!isWanted(city, catalog.realm(), rand)) {
            return Subway.NONE;
        }
        List<Station> stations = stations();
        String[][] names = catalog.realm() == Realm.NETHER ? NETHER_LINES : LINES;
        int lineCount = Math.min(names.length, Math.min(1 + city.radius() / 330, (stations.size() - 1) / 3));
        if (lineCount < 1) {
            return Subway.NONE;
        }

        // Sort the outer stations around the compass and deal them out, so each line fans out both ways
        List<Integer> outer = new ArrayList<>();
        for (int i = 1; i < stations.size(); i++) {
            outer.add(i);
        }
        outer.sort(Comparator.comparingDouble(i -> angle(stations.get(i))));
        int arms = lineCount * 2;
        double start = angle(stations.get(outer.getFirst()));
        List<List<Integer>> spokes = new ArrayList<>();
        for (int i = 0; i < arms; i++) {
            spokes.add(new ArrayList<>());
        }
        for (int station : outer) {
            double turn = Math.IEEEremainder(angle(stations.get(station)) - start, Math.PI * 2);
            spokes.get((int) ((turn < 0 ? turn + Math.PI * 2 : turn) / (Math.PI * 2) * arms) % arms).add(station);
        }

        List<Line> lines = new ArrayList<>();
        for (int i = 0; i < lineCount; i++) {
            List<Integer> stops = new ArrayList<>(spoke(stations, spokes.get(i)).reversed());
            stops.add(0);
            stops.addAll(spoke(stations, spokes.get(i + lineCount)));
            if (stops.size() > 2) {
                lines.add(new Line(names[i][0], names[i][1], List.copyOf(stops), track(stations, stops)));
            }
        }
        return prune(stations, lines);
    }

    private List<Station> stations() {
        List<Wish> wishes = new ArrayList<>();
        for (Landmark landmark : plan.landmarks()) {
            double pull = switch (landmark.type().tier()) {
                case CIVIC -> 0.7;
                case TRADE -> 1;
                case WONDER -> 1.2;
            };
            wishes.add(new Wish(landmark.type().name(), landmark.x(), landmark.z(), pull + landmark.type().size() / 160.0));
        }
        for (int x = plan.minX(); x < plan.minX() + plan.width(); x += 64) {
            for (int z = plan.minZ(); z < plan.minZ() + plan.width(); z += 64) {
                District district = plan.districtAt(x, z);
                if (district != District.NONE) {
                    double demand = plan.densityAt(x, z) * 1.6 + (district == District.INDUSTRIAL ? 0.3 : 0);
                    wishes.add(new Wish(null, x + rand.between(-20, 20), z + rand.between(-20, 20), demand));
                }
            }
        }
        wishes.sort(Comparator.comparingDouble(Wish::demand).reversed());

        List<Station> stations = new ArrayList<>();
        Set<String> names = new HashSet<>();
        stations.add(new Station(city.identity().ids().contains("capital") ? "Capitol Square" : "Old Square", city.x(), city.z()));
        names.add(stations.getFirst().name());
        int most = 5 + city.radius() / 55;
        for (Wish wish : wishes) {
            if (stations.size() >= most) {
                break;
            }
            Vec entrance = nearestStreet(wish.x, wish.z);
            if (entrance == null || stations.stream().anyMatch(s -> entrance.distanceTo(s.x(), s.z()) < GAP)) {
                continue;
            }
            String name = wish.name;
            for (int tries = 0; name == null || !names.add(name); tries++) {
                name = Identity.name(rand, catalog.nameParts(), List.of("{n} Street", "{n} Road", "{n} Hill", "{n} Lane", "{n}"));
            }
            stations.add(new Station(name, (int) entrance.x(), (int) entrance.z()));
        }
        return stations;
    }

    /** Orders a line's stations outwards from the centre, skipping any that would make it double back. */
    private List<Integer> spoke(List<Station> stations, List<Integer> members) {
        List<Integer> sorted = new ArrayList<>(members);
        sorted.sort(Comparator.comparingDouble(i -> fromCentre(stations.get(i))));
        List<Integer> kept = new ArrayList<>();
        Station last = stations.getFirst();
        double heading = Double.NaN;
        for (int i : sorted) {
            Station next = stations.get(i);
            double towards = Math.atan2(next.z() - last.z(), next.x() - last.x());
            if (!Double.isNaN(heading) && Math.abs(Math.IEEEremainder(towards - heading, Math.PI * 2)) > 1.15) {
                continue;
            }
            kept.add(i);
            heading = towards;
            last = next;
        }
        return kept;
    }

    /** A smooth curve through the stops. */
    private static List<Vec> track(List<Station> stations, List<Integer> stops) {
        List<Vec> track = new ArrayList<>();
        for (int i = 0; i < stops.size() - 1; i++) {
            Station a = stations.get(stops.get(Math.max(0, i - 1)));
            Station b = stations.get(stops.get(i));
            Station c = stations.get(stops.get(i + 1));
            Station d = stations.get(stops.get(Math.min(stops.size() - 1, i + 2)));
            int steps = Math.max(4, (int) (Math.hypot(c.x() - b.x(), c.z() - b.z()) / 12));
            for (int s = 0; s < steps; s++) {
                double t = s / (double) steps;
                track.add(new Vec(curve(a.x(), b.x(), c.x(), d.x(), t), curve(a.z(), b.z(), c.z(), d.z(), t)));
            }
        }
        Station end = stations.get(stops.getLast());
        track.add(new Vec(end.x(), end.z()));
        return List.copyOf(track);
    }

    private static double curve(double a, double b, double c, double d, double t) {
        return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
    }

    /** Forgets stations that no line ended up serving. */
    private static Subway prune(List<Station> stations, List<Line> lines) {
        if (lines.isEmpty()) {
            return Subway.NONE;
        }
        List<Integer> used = lines.stream().flatMap(line -> line.stops().stream()).distinct().sorted().toList();
        List<Line> renumbered = lines.stream().map(line -> new Line(line.name(), line.colour(),
                line.stops().stream().map(used::indexOf).toList(), line.track())).toList();
        return new Subway(used.stream().map(stations::get).toList(), renumbered);
    }

    private Vec nearestStreet(double x, double z) {
        Vec best = null;
        double bestDistance = 90;
        for (Street street : streets) {
            if (street.kind() == Kind.CANAL) {
                continue;
            }
            for (Vec point : street.points()) {
                double distance = point.distanceTo(x, z);
                if (distance < bestDistance && !plan.isWater(point.x(), point.z())) {
                    bestDistance = distance;
                    best = point;
                }
            }
        }
        return best;
    }

    private double angle(Station station) {
        return Math.atan2(station.z() - city.z(), station.x() - city.x());
    }

    private double fromCentre(Station station) {
        return Math.hypot(station.x() - city.x(), station.z() - city.z());
    }
}
