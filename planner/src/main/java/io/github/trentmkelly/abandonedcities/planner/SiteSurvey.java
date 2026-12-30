package io.github.trentmkelly.abandonedcities.planner;

import java.util.Map;

/**
 * What the land around a site is like. Traits and landmarks use these numbers, by name, to decide if they fit.
 *
 * @param nearWater   share of water within a short walk
 * @param sea         share of water in the wider area, which tells a coast from a river
 * @param relief      how hilly it is: standard deviation of the height, in blocks
 * @param elevation   height above the sea, in blocks
 */
public record SiteSurvey(double nearWater, double sea, double relief, double elevation,
                         double temperature, double moisture) {

    static SiteSurvey of(Terrain terrain, int x, int z) {
        double near = waterShare(terrain, x, z, 110, 330);
        double far = waterShare(terrain, x, z, 500, 1100);
        double sum = 0;
        double squares = 0;
        int count = 0;
        for (int dx = -480; dx <= 480; dx += 120) {
            for (int dz = -480; dz <= 480; dz += 120) {
                double h = Math.max(terrain.seaLevel(), terrain.height(x + dx, z + dz));
                sum += h;
                squares += h * h;
                count++;
            }
        }
        double mean = sum / count;
        return new SiteSurvey(near, far, Math.sqrt(Math.max(0, squares / count - mean * mean)),
                terrain.height(x, z) - terrain.seaLevel(), terrain.temperature(x, z), terrain.moisture(x, z));
    }

    private static double waterShare(Terrain terrain, int x, int z, int inner, int outer) {
        int water = 0;
        int count = 0;
        for (int ring = 0; ring < 3; ring++) {
            double radius = inner + (outer - inner) * ring / 2.0;
            for (int i = 0; i < 16; i++) {
                double angle = Math.PI * 2 * (i + ring * 0.33) / 16;
                if (terrain.isWater(x + (int) (Math.cos(angle) * radius), z + (int) (Math.sin(angle) * radius))) {
                    water++;
                }
                count++;
            }
        }
        return (double) water / count;
    }

    /** True if every named number lies within its [min, max] range. */
    boolean fits(Map<String, double[]> requirements) {
        for (Map.Entry<String, double[]> entry : requirements.entrySet()) {
            double value = get(entry.getKey());
            if (value < entry.getValue()[0] || value > entry.getValue()[1]) {
                return false;
            }
        }
        return true;
    }

    double get(String name) {
        return switch (name) {
            case "near_water" -> nearWater;
            case "sea" -> sea;
            case "relief" -> relief;
            case "elevation" -> elevation;
            case "temperature" -> temperature;
            case "moisture" -> moisture;
            default -> throw new IllegalArgumentException("Unknown site property '" + name + "'");
        };
    }
}
