package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Highway;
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

    private final long seed;
    private final int sea;
    private final Lines<Highway> lines = new Lines<>(SHOULDER + 1);

    HighwayBuilder(long seed, int sea, Highway highway) {
        this.seed = seed;
        this.sea = sea;
        List<Road.Point> points = highway.road().points();
        double along = 0;
        for (int i = 1; i < points.size(); i++) {
            Lines.Segment<Highway> segment = new Lines.Segment<>(highway, i, points.get(i - 1).x(), points.get(i - 1).z(),
                    points.get(i).x(), points.get(i).z(), along);
            lines.add(segment);
            along += segment.length();
        }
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
        List<Road.Point> points = hit.segment().owner().road().points();
        Road.Point a = points.get(hit.segment().index() - 1);
        Road.Point b = points.get(hit.segment().index());
        Kind kind = hit.t() < 0.5 ? a.kind() : b.kind();
        double level = a.y() + (b.y() - a.y()) * hit.t();
        for (Site city : cities) {
            double influence = city.ground.influence(x + 0.5, z + 0.5);
            if (city.layout.lots().roadAt(x, z) != null || city.layout.lots().isPavement(x, z) || city.layout.lots().lotAt(x, z) != null) {
                return;
            }
            // Arrive at street level
            level += (city.ground.level(x + 0.5, z + 0.5) - level) * influence;
        }
        int surface = canvas.surface(x, z);
        double across = Math.abs(hit.across());
        boolean deck = across < HALF_WIDTH;
        int halves = (int) Math.round(level * 2);
        boolean slab = Math.floorMod(halves, 2) == 1;
        int top = Math.floorDiv(halves, 2) - (slab ? 0 : 1);
        int along = (int) Math.floor(hit.along());

        if (kind == Kind.TUNNEL && surface > top + 7) {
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
            for (int y = target; y < surface; y++) {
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
            if (across > HALF_WIDTH - 1 && (kind != Kind.GROUND)) {
                canvas.set(x, top + 1, z, "stone_brick_wall");
            } else if (across < 0.6 && roll(x, 3, z) > 0.15) {
                canvas.set(x, top + 1, z, "stone_brick_wall");
            }
        }
    }

    private String surface(int x, int z, double across, int along) {
        double roll = roll(x, 1, z);
        double patch = Rand.roll(seed, Math.floorDiv(x, 4), 2, Math.floorDiv(z, 4));
        if (patch < 0.06 && roll < 0.7) {
            return roll < 0.35 ? "gravel" : "grass_block";
        }
        if (Math.abs(across - 3.2) < 0.5 && Math.floorMod(along, 10) < 5 && roll > 0.15) {
            return "white_concrete";
        }
        return across > HALF_WIDTH - 1 ? "light_gray_concrete" : roll < 0.12 ? "gray_concrete_powder" : roll < 0.16 ? "tuff" : "gray_concrete";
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
                canvas.set(x, y, z, roll(x, y, z) < 0.12 ? "cracked_stone_bricks" : "stone_bricks");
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
            canvas.set(x, y, z, shell ? roll(x, y, z) < 0.2 ? "cracked_stone_bricks" : "stone_bricks" : AIR);
        }
        if (!wall && Math.floorMod(along, 16) < 2 && across > 2 && across < 4) {
            canvas.set(x, top + height + 1, z, roll(along / 16, 5, 0) < 0.15 ? "sea_lantern" : "light_gray_concrete");
        }
    }

    private double roll(int x, int y, int z) {
        return Rand.roll(seed, x, y, z);
    }
}
