package io.github.trentmkelly.abandonedcities.builder;

import java.util.ArrayList;
import java.util.List;

/** A round wall clad in metal, with towers all the way around and a gate for each avenue. */
final class SunkenWall {

    private record Tower(int x, int z, int height, boolean gate, boolean armed) {
    }

    private static final double THICK = 1.6;
    /** Half the width of a gate. */
    private static final int GATE = 5;
    private static final double TOWER = 4.4;
    /** Height of the pointed roof of a tower. */
    private static final int SPIRE = 11;

    private final Basin basin;
    private final int radius;
    private final int ground;
    private final int height;
    private final String metal;
    private final String pattern;
    private final List<Tower> towers = new ArrayList<>();

    SunkenWall(Basin basin, int radius, int ground, int height, String metal, String pattern) {
        this.basin = basin;
        this.radius = radius;
        this.ground = ground;
        this.height = height;
        this.metal = metal;
        this.pattern = pattern;
        for (int side = 0; side < 4; side++) {
            double angle = side * Math.PI / 2;
            double off = Math.asin((GATE + TOWER + 0.2) / radius);
            tower(angle - off, 13, true);
            tower(angle + off, 13, true);
        }
        int between = Math.max(1, radius / 40);
        for (int i = 0; i < 4 * between; i++) {
            tower((i + 0.5) * Math.PI / 2 / between, 9, false);
        }
    }

    private void tower(double angle, int tall, boolean gate) {
        int x = basin.x + (int) Math.round(Math.cos(angle) * radius);
        int z = basin.z + (int) Math.round(Math.sin(angle) * radius);
        towers.add(new Tower(x, z, height + tall - 8, gate, basin.roll(x, 0, z) < 0.4));
    }

    void build(Canvas canvas) {
        for (int x = canvas.minX(); x < canvas.minX() + 16; x++) {
            for (int z = canvas.minZ(); z < canvas.minZ() + 16; z++) {
                double off = Math.abs(basin.distance(x, z) - radius);
                if (off < TOWER + 3 && basin.beside(x, z) > GATE) {
                    double damage = basin.damage(x, z);
                    int left = damage == 0 ? 99 : (int) Math.round((1 - damage * 1.7) * height + basin.patch(x, z) * 5 - 2);
                    if (off <= THICK) {
                        wall(canvas, x, z, off, left);
                    }
                    for (Tower tower : towers) {
                        double from = Math.hypot(x - tower.x, z - tower.z);
                        if (from <= TOWER) {
                            tower(canvas, tower, x, z, from, left);
                        }
                    }
                }
            }
        }
    }

    private void wall(Canvas canvas, int x, int z, double off, int left) {
        double around = Math.atan2(z - basin.z, x - basin.x) * radius;
        for (int up = 1; up <= Math.min(height, left); up++) {
            boolean seam = up == height - 1;
            canvas.set(x, ground + up, z, seam && Math.floorMod((int) Math.floor(around), 5) == 0 ? "sea_lantern" : up == 1 || up == height ? "polished_calcite" : seam || up == 2 ? pattern : metal);
        }
        // Fins instead of battlements
        if (off < 0.7 && left > height && Math.floorMod((int) Math.floor(around), 4) < 2) {
            canvas.set(x, ground + height + 1, z, "polished_calcite_wall[up=true,waterlogged=true]");
        }
    }

    private void tower(Canvas canvas, Tower tower, int x, int z, double from, int left) {
        boolean shell = from > TOWER - 1.3;
        boolean way = Math.min(Math.abs(x - tower.x), Math.abs(z - tower.z)) == 0;
        for (int up = 1; up <= Math.min(tower.height, left * 2); up++) {
            boolean floor = up == tower.height - 6;
            boolean opening = shell && way && (up <= 3 && basin.distance(x, z) < radius - 2 || up >= tower.height - 4 && up <= tower.height - 2);
            if (!shell && !(floor && from > 1.2) || opening) {
                canvas.set(x, ground + up, z, Drowned.WATER);
            } else {
                canvas.set(x, ground + up, z, floor && !shell ? "smooth_quartz" : up == tower.height ? "sea_lantern" : up % 6 == 0 ? pattern : up == 1 ? "polished_calcite" : metal);
            }
        }
        if (tower.armed && x == tower.x + 2 && z == tower.z && left > 90) {
            canvas.container(x, ground + tower.height - 5, z, "chest[facing=west,waterlogged=true]", "deep/armory");
        }
        // A pointed dome
        for (int up = 1; up <= SPIRE && left > tower.height; up++) {
            double t = (double) up / SPIRE;
            double wide = TOWER * Math.pow(Math.cos(t * Math.PI / 2), 1.25) * (1 + 0.18 * Math.sin(t * Math.PI));
            if (from <= Math.max(0.4, wide)) {
                boolean inside = from <= wide - 1.5;
                canvas.set(x, ground + tower.height + up, z, inside ? Drowned.WATER : up == SPIRE ? "end_rod[facing=up]" : from < 0.5 ? "sea_lantern" : tower.gate ? "waxed_cut_copper" : "polished_calcite");
            }
        }
    }
}
