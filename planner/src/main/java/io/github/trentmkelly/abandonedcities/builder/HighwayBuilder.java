package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityPlan;
import io.github.trentmkelly.abandonedcities.planner.Highway;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.LotMap;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Road;
import io.github.trentmkelly.abandonedcities.planner.Road.Kind;

import java.util.List;

import static io.github.trentmkelly.abandonedcities.builder.Decay.AIR;

/** Highways through open country. They cut into hills, stand on fill, and only leave the ground where they must. */
final class HighwayBuilder {

    static final double HALF_WIDTH = 6.5;
    private static final int SHOULDER = 9;
    private static final int PIER_SPACING = 26;
    /** Over this many blocks, a street's sideways tilt levels out into the flat highway. */
    private static final double UNTILT = 32;

    /**
     * Where the main road of a city ends and the highway begins.
     *
     * @param point  index of the last point that is a street
     * @param along  distance of that point along the highway
     */
    private record Gate(int point, double along, Ground ground) {
    }

    /** The highway's own heights, adjusted to meet the streets at both ends. */
    private record Profile(double[] y, Kind[] kinds, Gate from, Gate to) {
    }

    private final long seed;
    private final int sea;
    private final Planner planner;
    private final Highway highway;
    private final boolean intact;
    private final Lines<Highway> lines = new Lines<>(SHOULDER + 1);
    private volatile Profile profile;

    HighwayBuilder(long seed, int sea, Planner planner, Highway highway, boolean intact) {
        this.seed = seed;
        this.sea = sea;
        this.planner = planner;
        this.highway = highway;
        this.intact = intact;
        List<Road.Point> points = highway.road().points();
        double along = 0;
        for (int i = 1; i < points.size(); i++) {
            Lines.Segment<Highway> segment = new Lines.Segment<>(highway, i, points.get(i - 1).x(), points.get(i - 1).z(),
                    points.get(i).x(), points.get(i).z(), along);
            lines.add(segment);
            along += segment.length();
        }
    }

    /** Asks both cities for their plans, so this waits until the highway is really being built. */
    private Profile profile() {
        Profile known = profile;
        if (known == null) {
            // Two threads may both work it out, and get the same result
            known = grade();
            profile = known;
        }
        return known;
    }

    private Profile grade() {
        List<Road.Point> points = highway.road().points();
        int n = points.size();
        double[] along = new double[n];
        double[] y = new double[n];
        for (int i = 0; i < n; i++) {
            y[i] = points.get(i).y();
            along[i] = i == 0 ? 0 : along[i - 1] + Math.hypot(points.get(i).x() - points.get(i - 1).x(), points.get(i).z() - points.get(i - 1).z());
        }
        Gate from = gate(highway.from(), points, along, false);
        Gate to = gate(highway.to(), points.reversed(), along, true);
        for (Gate gate : new Gate[]{from, to}) {
            double street = gate.ground.level(points.get(gate.point).x(), points.get(gate.point).z());
            for (int i = 0; i < n; i++) {
                double most = Math.abs(along[i] - gate.along) * Road.MAX_GRADE;
                y[i] = Math.max(street - most, Math.min(street + most, y[i]));
            }
        }
        Kind[] kinds = new Kind[n];
        for (int i = 0; i < n; i++) {
            double land = planner.heightAt(points.get(i).x(), points.get(i).z());
            kinds[i] = land < sea ? Kind.BRIDGE : y[i] - land > 7 ? Kind.VIADUCT : land - y[i] > 9 ? Kind.TUNNEL : Kind.GROUND;
        }
        return new Profile(y, kinds, from, to);
    }

    private Gate gate(City city, List<Road.Point> outward, double[] along, boolean reversed) {
        CityPlan plan = planner.plan(city);
        int last = Math.max(0, plan.pointsInside(outward) - 1);
        int point = reversed ? outward.size() - 1 - last : last;
        return new Gate(point, along[point], new Ground(plan, !intact && city.identity().has("flood")));
    }

    double[] heights() {
        return profile().y;
    }

    int firstPoint() {
        return profile().from.point;
    }

    int lastPoint() {
        return profile().to.point;
    }

    void build(Canvas canvas, List<Site> cities) {
        if (lines.near(canvas.minX() + 8, canvas.minZ() + 8).isEmpty()) {
            return;
        }
        for (int x = canvas.minX(); x < canvas.minX() + 16; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                Lines.Hit<Highway> hit = lines.nearest(x + 0.5, z + 0.5);
                if (hit != null && Math.abs(hit.across()) < SHOULDER) {
                    column(canvas, cities, x, z, hit);
                }
            }
        }
    }

    private void column(Canvas canvas, List<Site> cities, int x, int z, Lines.Hit<Highway> hit) {
        Profile profile = profile();
        int i = hit.segment().index();
        if (i <= profile.from.point || i > profile.to.point) {
            return;
        }
        Kind kind = profile.kinds[hit.t() < 0.5 ? i - 1 : i];
        double level = profile.y[i - 1] + (profile.y[i] - profile.y[i - 1]) * hit.t();
        level += tilt(profile.from, x, z, hit) + tilt(profile.to, x, z, hit);
        int surface = canvas.surface(x, z);
        boolean overStreet = false;
        for (Site city : cities) {
            surface = city.landscaped(x, z, surface);
            LotMap lots = city.layout.lots();
            if (lots.lotAt(x, z) != null) {
                return;
            }
            if (lots.roadAt(x, z) != null || lots.isPavement(x, z)) {
                if (level < city.ground.level(x + 0.5, z + 0.5) + 7) {
                    return;
                }
                overStreet = true;
            }
        }
        double across = Math.abs(hit.across());
        boolean deck = across < HALF_WIDTH;
        int halves = (int) Math.round(level * 2);
        boolean slab = Math.floorMod(halves, 2) == 1;
        int top = Math.floorDiv(halves, 2) - (slab ? 0 : 1);
        int along = (int) Math.floor(hit.along());

        if (canvas instanceof Underworld under && !under.isOpen(x, z)) {
            // No city made room here, so the road cuts through walls and leaps over caves as they come
            boolean buried = under.isBuried(x, top, z);
            kind = buried ? Kind.TUNNEL : Kind.VIADUCT;
            if (buried) {
                tunnel(canvas, x, z, top, across, along);
            } else if (deck) {
                bridge(canvas, x, z, top, across, along, top + 5);
            }
        } else if (overStreet) {
            if (!deck) {
                return;
            }
            canvas.set(x, top - 1, z, "smooth_stone");
        } else if (kind == Kind.TUNNEL && surface > top + 7) {
            tunnel(canvas, x, z, top, across, along);
        } else if (kind == Kind.BRIDGE || kind == Kind.VIADUCT || surface < Math.min(sea - 1, top - 5)) {
            if (!deck) {
                return;
            }
            bridge(canvas, x, z, top, across, along, surface);
        } else {
            // On the ground: level the road bed, and slope the land beside it
            int slope = deck ? 0 : (int) Math.round((across - HALF_WIDTH) * 1.3);
            int target = deck ? top + 1 : Math.max(top + 1 - slope, Math.min(top + 1 + slope, surface));
            if (!deck && surface < sea) {
                return;
            }
            String ground = canvas.topBlock(x, z);
            for (int y = target - 1; y > target - 30 && (y >= surface - 1 || !canvas.isSolid(x, y, z)); y--) {
                canvas.set(x, y, z, deck ? "stone" : y == target - 1 ? ground : "dirt");
            }
            // A little higher than the land, in case something already grows there
            for (int y = target; y < surface + (deck ? 3 : 0); y++) {
                canvas.set(x, y, z, AIR);
            }
            if (!deck) {
                return;
            }
        }
        if (deck) {
            String surfaceBlock = surface(x, z, across, along);
            canvas.set(x, slab ? top - 1 : top, z, surfaceBlock);
            if (slab) {
                canvas.set(x, top, z, surfaceBlock.equals("grass_block") || surfaceBlock.equals("gravel") ? AIR
                        : (surfaceBlock.endsWith("_concrete") ? surfaceBlock : "gray_concrete") + "_slab");
            }
            if (across > HALF_WIDTH - 1 && (kind != Kind.GROUND || overStreet || surface < top - 5)) {
                canvas.set(x, top + 1, z, "stone_brick_wall");
            } else if (across < 0.6 && (intact || roll(x, 3, z) > 0.15)) {
                canvas.set(x, top + 1, z, "stone_brick_wall");
            }
        }
    }

    /** Close to a street that slopes sideways, the highway does too, so that they meet without a step. */
    private static double tilt(Gate gate, int x, int z, Lines.Hit<Highway> hit) {
        double weight = 1 - Math.abs(hit.along() - gate.along) / UNTILT;
        if (weight <= 0) {
            return 0;
        }
        Lines.Segment<Highway> s = hit.segment();
        double middle = gate.ground.level(s.x1() + (s.x2() - s.x1()) * hit.t(), s.z1() + (s.z2() - s.z1()) * hit.t());
        return (gate.ground.level(x + 0.5, z + 0.5) - middle) * weight;
    }

    private String surface(int x, int z, double across, int along) {
        double roll = roll(x, 1, z);
        double patch = Rand.roll(seed, Math.floorDiv(x, 4), 2, Math.floorDiv(z, 4));
        if (!intact && patch < 0.06 && roll < 0.7) {
            return roll < 0.35 ? "gravel" : "grass_block";
        }
        if (Math.abs(across - 3.2) < 0.5 && Math.floorMod(along, 10) < 5 && (intact || roll > 0.15)) {
            return "white_concrete";
        }
        return across > HALF_WIDTH - 1 ? "light_gray_concrete" : intact ? "gray_concrete" : roll < 0.12 ? "gray_concrete_powder" : roll < 0.16 ? "tuff" : "gray_concrete";
    }

    private void bridge(Canvas canvas, int x, int z, int top, double across, int along, int surface) {
        canvas.set(x, top - 1, z, "smooth_stone");
        canvas.set(x, top - 2, z, across > HALF_WIDTH - 2.5 || across < 1 ? "stone_bricks" : AIR);
        int toPier = Math.floorMod(along, PIER_SPACING);
        if (toPier < 3) {
            boolean head = across < HALF_WIDTH - 1;
            boolean leg = across > 2 && across < 5;
            for (int y = top - 2; head && y >= top - 3; y--) {
                canvas.set(x, y, z, "stone_bricks");
            }
            for (int y = top - 4; leg && y > top - 120 && (y >= surface - 1 || !canvas.isSolid(x, y, z)); y--) {
                canvas.set(x, y, z, bricks(x, y, z, 0.12));
            }
        }
        for (int y = top + 1; y < Math.max(surface, top + 5); y++) {
            canvas.set(x, y, z, AIR);
        }
    }

    private void tunnel(Canvas canvas, int x, int z, int top, double across, int along) {
        if (across > HALF_WIDTH + 1) {
            return;
        }
        boolean wall = across >= HALF_WIDTH;
        int height = across > HALF_WIDTH - 1.5 ? 5 : 6;
        canvas.set(x, top - 1, z, "stone_bricks");
        for (int y = top; y <= top + height + 1; y++) {
            boolean shell = wall || y == top + height + 1 || y > top + height;
            canvas.set(x, y, z, shell ? bricks(x, y, z, 0.2) : AIR);
        }
        if (!wall && Math.floorMod(along, 16) < 2 && across > 2 && across < 4) {
            canvas.set(x, top + height + 1, z, intact || roll(along / 16, 5, 0) < 0.15 ? "sea_lantern" : "light_gray_concrete");
        }
    }

    private String bricks(int x, int y, int z, double cracked) {
        return !intact && roll(x, y, z) < cracked ? "cracked_stone_bricks" : "stone_bricks";
    }

    private double roll(int x, int y, int z) {
        return Rand.roll(seed, x, y, z);
    }
}
