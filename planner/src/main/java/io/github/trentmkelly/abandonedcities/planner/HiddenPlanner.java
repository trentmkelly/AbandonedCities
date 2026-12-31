package io.github.trentmkelly.abandonedcities.planner;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Looks for a city that could keep a secret, and for solid ground beside it. */
final class HiddenPlanner {

    private static final int TRIES = 24;
    private static final int STEP = 32;
    /** The land has to be at least this high everywhere above it, so that no sea or river breaks in. */
    private static final int LEAST_HEIGHT = 57;
    /** Rock between the outskirts above and the cavern, in blocks, and how much more there may be. */
    private static final int APART = 24;
    private static final int FURTHER = 280;

    private final long seed;
    private final Terrain terrain;
    private final Planner planner;

    HiddenPlanner(long seed, Terrain terrain, Planner planner) {
        this.seed = seed;
        this.terrain = terrain;
        this.planner = planner;
    }

    /** Longest way from the middle of a host to that of the city below, for hosts up to this size. */
    static int furthest(int radius) {
        return Planner.reach(radius) + HiddenCity.REACH + APART + FURTHER;
    }

    /** Null if no city in this square of the world can have one. */
    HiddenCity find(int cellX, int cellZ, int spacing) {
        List<City> hosts = new ArrayList<>(planner.citiesIn(cellX * spacing, cellZ * spacing, cellX * spacing + spacing - 1, cellZ * spacing + spacing - 1));
        // The way down begins in a subway, and water would find it too
        hosts.removeIf(city -> !SubwayPlanner.isWanted(seed, city, Realm.OVERWORLD) || city.identity().ending().id().equals("flood"));
        Rand rand = Rand.at(seed, "hidden", cellX, cellZ);
        Collections.shuffle(hosts, new Random(rand.nextLong()));
        for (City host : hosts) {
            double start = rand.between(0, Math.PI * 2);
            for (int i = 0; i < TRIES; i++) {
                double angle = start + i * Math.PI * 2 * 0.381966;
                double distance = Planner.reach(host.radius()) + HiddenCity.REACH + APART + rand.nextDouble() * FURTHER;
                int x = host.x() + (int) Math.round(Math.cos(angle) * distance);
                int z = host.z() + (int) Math.round(Math.sin(angle) * distance);
                if (isSolid(x, z) && planner.citiesTouching(x - HiddenCity.REACH, z - HiddenCity.REACH, x + HiddenCity.REACH, z + HiddenCity.REACH).isEmpty()) {
                    return new HiddenCity(x, z, Rand.at(seed, "hidden_luck", x, z).nextLong(), host);
                }
            }
        }
        return null;
    }

    private boolean isSolid(int x, int z) {
        for (int dx = -HiddenCity.REACH; dx <= HiddenCity.REACH; dx += STEP) {
            for (int dz = -HiddenCity.REACH; dz <= HiddenCity.REACH; dz += STEP) {
                if (Math.hypot(dx, dz) <= HiddenCity.REACH && terrain.height(x + dx, z + dz) < LEAST_HEIGHT) {
                    return false;
                }
            }
        }
        return true;
    }
}
