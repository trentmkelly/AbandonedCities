package io.github.trentmkelly.abandonedcities.planner;

import java.util.ArrayList;
import java.util.List;

/**
 * Which way streets want to run at each point. Every influence proposes a crossing of two directions, and the
 * proposals are blended, so a grid bends gradually into a hillside or a harbour front.
 */
final class StreetField {

    private record Quarter(double x, double z, double angle) {
    }

    private final CityPlan plan;
    private final List<Quarter> quarters = new ArrayList<>();
    private final Noise wander;
    private final double looseness;
    private final double coreRadius;

    StreetField(Rand rand, CityPlan plan) {
        this.plan = plan;
        this.wander = new Noise(rand.nextLong());
        City city = plan.city();
        List<String> traits = city.identity().ids();
        boolean planned = traits.contains("capital") || traits.contains("rebuilt") || traits.contains("great_avenue");
        this.looseness = planned ? 0.06 : traits.contains("peaked_early") || traits.contains("always_poor") ? 0.4 : 0.2;
        this.coreRadius = city.radius() * Math.max(0.14, city.identity().fortune().value("old_core", 0.24)) * 1.1;

        // Different landowners laid out different quarters, each with its own idea of straight. Blocks prefer angles
        // that make tidy staircases.
        double[] tidy = {0, 0, 0, 0, Math.PI / 4, Math.atan(0.5), -Math.atan(0.5)};
        double main = tidy[rand.nextInt(tidy.length)];
        int count = planned ? 2 : 4 + city.radius() / 200;
        for (int i = 0; i < count; i++) {
            double angle = Math.PI * 2 * (i + rand.nextDouble()) / count;
            double distance = city.radius() * rand.between(0.3, 0.8);
            quarters.add(new Quarter(city.x() + Math.cos(angle) * distance, city.z() + Math.sin(angle) * distance,
                    rand.chance(planned ? 0.9 : 0.5) ? main : tidy[rand.nextInt(tidy.length)]));
        }
    }

    /** One of the four directions a street could take here; the others are quarter turns from it. */
    double angleAt(double x, double z) {
        double[] sum = new double[2];
        for (Quarter quarter : quarters) {
            double d2 = ((quarter.x - x) * (quarter.x - x) + (quarter.z - z) * (quarter.z - z)) / (170.0 * 170);
            add(sum, quarter.angle + wander.sample(x / 340, z / 340) * looseness, 1 / (0.02 + d2 * d2));
        }
        // Whatever the quarters agreed on now counts as one voice
        double strength = Math.sqrt(sum[0] * sum[0] + sum[1] * sum[1]);
        sum[0] /= strength;
        sum[1] /= strength;

        City city = plan.city();
        double dx = x - city.x();
        double dz = z - city.z();
        double core = Math.sqrt(dx * dx + dz * dz) / coreRadius;
        add(sum, Math.atan2(dz, dx) + wander.sample(x / 90, z / 90) * 0.35, 2.5 * Math.exp(-core * core));

        double east = (plan.heightAt(x + 24, z) - plan.heightAt(x - 24, z)) / 48;
        double south = (plan.heightAt(x, z + 24) - plan.heightAt(x, z - 24)) / 48;
        double slope = Math.sqrt(east * east + south * south);
        if (slope > 0.05) {
            add(sum, Math.atan2(south, east), Math.min(4, (slope - 0.05) * 28));
        }
        shore(sum, x, z);
        return Math.atan2(sum[1], sum[0]) / 4;
    }

    /** Streets near water run along it and down to it. */
    private void shore(double[] sum, double x, double z) {
        for (int reach = 32; reach <= 96; reach += 32) {
            double wx = 0;
            double wz = 0;
            for (int i = 0; i < 12; i++) {
                double angle = Math.PI * 2 * i / 12;
                if (plan.isWater(x + Math.cos(angle) * reach, z + Math.sin(angle) * reach)) {
                    wx += Math.cos(angle);
                    wz += Math.sin(angle);
                }
            }
            if (wx * wx + wz * wz > 0.5) {
                add(sum, Math.atan2(wz, wx), 2.4 * (1 - reach / 128.0));
                return;
            }
        }
    }

    /** Multiplying by four makes all four directions of a crossing count as the same one. */
    private static void add(double[] sum, double angle, double weight) {
        sum[0] += Math.cos(angle * 4) * weight;
        sum[1] += Math.sin(angle * 4) * weight;
    }
}
