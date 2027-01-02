package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.CityPlan;
import io.github.trentmkelly.abandonedcities.planner.Identity;

import java.util.ArrayList;
import java.util.List;

/**
 * The level a city's streets were graded to. Follows the land, but without its bumps, and never dips under water
 * unless the city sank.
 */
final class Ground {

    private static final int CELL = CityPlan.CELL;
    /** How far the outskirts blend into the wild, in cells. */
    private static final double BLEND = 2.4;
    private static final double SINK = 6;

    /** Water that covers no more cells than this was filled in when the city grew. */
    private static final int POND = 8;

    private final CityPlan plan;
    private final int size;
    private final double[] levels;
    private final double[] distance;
    private final double[] toWater;

    Ground(CityPlan plan, boolean sunk) {
        this.plan = plan;
        this.size = plan.width() / CELL;
        double[] raw = new double[size * size];
        this.distance = new double[size * size];
        this.toWater = new double[size * size];
        for (int i = 0; i < raw.length; i++) {
            double x = plan.minX() + (i % size + 0.5) * CELL;
            double z = plan.minZ() + (i / size + 0.5) * CELL;
            raw[i] = Math.max(plan.heightAt(x, z), plan.seaLevel() + 2);
            distance[i] = plan.contains(x, z) ? 0 : 99;
            toWater[i] = plan.isWater(x, z) ? 0 : 99;
        }
        this.levels = blur(blur(raw));
        if (sunk) {
            for (int i = 0; i < levels.length; i++) {
                double low = (plan.seaLevel() + 16 - levels[i]) / 12;
                levels[i] = Math.max(plan.seaLevel() - 4, levels[i] - SINK * Math.max(0, Math.min(1, low)));
            }
        }
        forgetPonds();
        for (double[] field : new double[][]{distance, toWater}) {
            spread(field, 1, 0, size * size);
            spread(field, -1, size * size - 1, -1);
        }
    }

    /** Whether the city went down with the ground it stands on. That takes longer than a few years. */
    static boolean isSunk(Identity identity, int damage) {
        return damage >= Mood.WEATHERED && identity.has("flood");
    }

    /** Height people walk at, before any kerb or step. */
    double level(double x, double z) {
        return sample(levels, x, z);
    }

    /** The same in half blocks, the finest step a road can take. */
    int halves(int x, int z) {
        return (int) Math.round(level(x + 0.5, z + 0.5) * 2);
    }

    /** 1 inside the city, falling to 0 where the land is left alone. */
    double influence(double x, double z) {
        double t = 1 - (sample(distance, x, z) - 0.8) / BLEND;
        t = Math.max(0, Math.min(1, t));
        return t * t * (3 - 2 * t);
    }

    /** 0 beside a river, lake or sea, rising to 1 where the city can ignore it. */
    double inland(double x, double z) {
        double t = Math.max(0, Math.min(1, (sample(toWater, x, z) - 1) / 1.5));
        return t * t * (3 - 2 * t);
    }

    private double sample(double[] field, double x, double z) {
        double gx = Math.max(0, Math.min(size - 1.001, (x - plan.minX()) / CELL - 0.5));
        double gz = Math.max(0, Math.min(size - 1.001, (z - plan.minZ()) / CELL - 0.5));
        int cx = (int) gx;
        int cz = (int) gz;
        double tx = gx - cx;
        double tz = gz - cz;
        int i = cx + cz * size;
        return (field[i] * (1 - tx) + field[i + 1] * tx) * (1 - tz) + (field[i + size] * (1 - tx) + field[i + size + 1] * tx) * tz;
    }

    private double[] blur(double[] from) {
        double[] to = new double[from.length];
        for (int cz = 0; cz < size; cz++) {
            for (int cx = 0; cx < size; cx++) {
                double total = 0;
                int count = 0;
                for (int z = Math.max(0, cz - 1); z <= Math.min(size - 1, cz + 1); z++) {
                    for (int x = Math.max(0, cx - 1); x <= Math.min(size - 1, cx + 1); x++) {
                        total += from[x + z * size];
                        count++;
                    }
                }
                to[cx + cz * size] = total / count;
            }
        }
        return to;
    }

    private void forgetPonds() {
        boolean[] seen = new boolean[size * size];
        for (int i = 0; i < seen.length; i++) {
            if (seen[i] || toWater[i] > 0) {
                continue;
            }
            List<Integer> body = new ArrayList<>(List.of(i));
            seen[i] = true;
            for (int next = 0; next < body.size(); next++) {
                int cx = body.get(next) % size;
                int cz = body.get(next) / size;
                for (int z = Math.max(0, cz - 1); z <= Math.min(size - 1, cz + 1); z++) {
                    for (int x = Math.max(0, cx - 1); x <= Math.min(size - 1, cx + 1); x++) {
                        if (!seen[x + z * size] && toWater[x + z * size] == 0) {
                            seen[x + z * size] = true;
                            body.add(x + z * size);
                        }
                    }
                }
            }
            if (body.size() <= POND) {
                body.forEach(cell -> toWater[cell] = 99);
            }
        }
    }

    /** One sweep of a distance transform. Two sweeps in opposite directions reach every cell. */
    private void spread(double[] field, int step, int from, int to) {
        for (int i = from; i != to; i += step) {
            int cx = i % size;
            int cz = i / size;
            int bx = cx - step;
            int bz = cz - step;
            boolean x = bx >= 0 && bx < size;
            boolean z = bz >= 0 && bz < size;
            if (x) {
                field[i] = Math.min(field[i], field[bx + cz * size] + 1);
            }
            if (z) {
                field[i] = Math.min(field[i], field[cx + bz * size] + 1);
                int ox = cx + step;
                if (x) {
                    field[i] = Math.min(field[i], field[bx + bz * size] + 1.41);
                }
                if (ox >= 0 && ox < size) {
                    field[i] = Math.min(field[i], field[ox + bz * size] + 1.41);
                }
            }
        }
    }
}
