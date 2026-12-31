package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.SunkenCity;

import java.util.ArrayList;
import java.util.List;

/** A crystal that shot out of the ground where the city broke. All of them lean away from its middle. */
record SunkenSpike(double x, double y, double z, double leanX, double leanZ, int length, double thick) {

    static List<SunkenSpike> scatter(Basin basin, Rand rand) {
        List<SunkenSpike> found = new ArrayList<>();
        for (int i = 0; i < 130; i++) {
            double angle = basin.broken + rand.between(-0.3, 0.3);
            double distance = 34 + Math.sqrt(rand.nextDouble()) * (SunkenCity.REACH - 70);
            int x = basin.x + (int) Math.round(Math.cos(angle) * distance);
            int z = basin.z + (int) Math.round(Math.sin(angle) * distance);
            double lean = rand.between(0.35, 1.1);
            // Many small ones and a few that are taller than a house
            double size = Math.pow(rand.nextDouble(), 2.2);
            int length = (int) (4 + size * (30 - distance / 16));
            double thick = 0.7 + length / 8.0 + rand.between(0, 0.5);
            Basin.Zone zone = Basin.zone(distance);
            if (basin.damage(x, z) > 0.25 && zone != Basin.Zone.SLOPE) {
                found.add(new SunkenSpike(x, basin.ground(x, z, 0) - 1, z, Math.cos(angle) * lean, Math.sin(angle) * lean, length, thick));
            }
        }
        return found;
    }

    void build(Canvas canvas) {
        int reach = length + 4;
        if (Math.abs(x - canvas.minX() - 8) > reach + 8 || Math.abs(z - canvas.minZ() - 8) > reach + 8) {
            return;
        }
        for (int up = 0; up <= length; up++) {
            double wide = thick * (1 - (double) up / (length + 1)) + 0.35;
            double middleX = x + leanX * up;
            double middleZ = z + leanZ * up;
            for (int atX = (int) Math.floor(middleX - wide); atX <= middleX + wide + 1; atX++) {
                for (int atZ = (int) Math.floor(middleZ - wide); atZ <= middleZ + wide + 1; atZ++) {
                    if (Math.abs(atX - middleX) + Math.abs(atZ - middleZ) <= wide * 1.25) {
                        canvas.set(atX, (int) y + up, atZ, up > length - 2 ? "purple_stained_glass" : (atX + atZ + up) % 5 == 0 ? "magenta_stained_glass" : "amethyst_block");
                    }
                }
            }
        }
    }
}
