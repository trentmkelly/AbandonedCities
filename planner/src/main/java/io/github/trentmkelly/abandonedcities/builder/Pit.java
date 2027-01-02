package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Noise;
import io.github.trentmkelly.abandonedcities.planner.Rand;

import java.util.List;

/** An open mine: four ramps wind down side by side, so that every bench is a road to the bottom. Positions are those of a {@link GreatPlan}. */
final class Pit {

    /** From the ground to the floor. */
    static final int DEPTH = 30;
    /** Height of a wall between two benches, and width of a bench. */
    private static final int STEP = 10;
    private static final int BENCH = 14;
    private static final int RAMPS = 4;
    /** Where on its way down a ramp is at the front. Something stands there that should not block its upper end. */
    private static final double PHASE = 0.15;

    private static final List<List<String>> ROCKS = List.of(
            List.of("terracotta", "orange_terracotta", "granite", "brown_terracotta", "red_sandstone", "white_terracotta", "granite", "red_terracotta"),
            List.of("stone", "andesite", "tuff", "stone", "blackstone", "diorite", "stone", "gray_terracotta"));
    private static final List<String> ORES = List.of("iron_ore", "coal_ore");

    private final int x;
    private final int z;
    private final int radius;
    private final List<String> rocks;
    private final String ore;
    private final Noise noise;
    private final long luck;

    Pit(int x, int z, int radius, long luck) {
        this.x = x;
        this.z = z;
        this.radius = radius;
        this.luck = luck;
        int kind = Rand.at(luck, "rocks", 0, 0).nextInt(ROCKS.size());
        this.rocks = ROCKS.get(kind);
        this.ore = ORES.get(kind);
        this.noise = new Noise(luck);
    }

    /** How far the ramp has come down here, counted in benches from the edge of the pit. Negative on the land around it. */
    private double turns(double atX, double atZ) {
        double dx = atX - x;
        double dz = atZ - z;
        double inside = radius - Math.hypot(dx, dz);
        return inside / BENCH + ramp(dx, dz);
    }

    private static double ramp(double dx, double dz) {
        double angle = Math.atan2(dx, dz) / (Math.PI * 2) * RAMPS + PHASE;
        return angle - Math.floor(angle);
    }

    /** Distance from its edge for places outside, 0 for those inside. */
    double distance(double atX, double atZ) {
        return Math.max(0, -turns(atX, atZ) * BENCH);
    }

    /** Height of the ground inside, seen from the land around it. */
    double level(double atX, double atZ) {
        double turns = turns(atX, atZ);
        double ramp = ramp(atX - x, atZ - z);
        return Math.max(-DEPTH, -STEP * (Math.floor(turns) + 1 - ramp));
    }

    /** What the walls show at this height. */
    String rock(int atX, int y, int atZ) {
        double roll = Rand.roll(luck, atX, y, atZ);
        double bend = noise.fractal(atX / 60.0, atZ / 60.0, 2) * 7;
        int band = (int) Math.floor((y + bend) / 2.4);
        if (roll < 0.035 && noise.sample(atX / 9.0 + y / 5.0, atZ / 9.0) > 0.25) {
            return ore;
        }
        return rocks.get(Math.floorMod((int) (Rand.hash(luck, band, 7) >>> 40), rocks.size()));
    }

    /** What people and machines stood on. */
    String floor(int atX, int y, int atZ) {
        double roll = Rand.roll(luck ^ 5, atX, y, atZ);
        double patch = noise.fractal(atX / 11.0, atZ / 11.0, 2);
        return patch > 0.2 ? roll < 0.75 ? "coarse_dirt" : "packed_mud" : patch < -0.25 && roll < 0.7 ? "tuff" : roll < 0.2 ? "coarse_dirt" : rock(atX, y, atZ);
    }
}
