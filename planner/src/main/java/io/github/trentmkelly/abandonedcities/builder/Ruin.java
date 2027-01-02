package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Noise;
import io.github.trentmkelly.abandonedcities.planner.Rand;

/** Where the roof of a cavern came down, and what that did to everything below. */
final class Ruin {

    private static final double REACH = 46;

    private final double reach;

    final Mood mood;
    /** The district it happened in, or -1. */
    final int district;
    final int x;
    final int z;
    private final Hollow hollow;
    private final Noise rough;

    Ruin(Hollow hollow, Mood mood, Rand rand) {
        this.hollow = hollow;
        this.mood = mood;
        this.reach = REACH * Mood.at(mood.damage(), 0, 0.5, 0.75, 1, 1.2, 1.4, 1.6);
        // Never beside the gate, or nobody would get in
        int where = 2 + rand.nextInt(2);
        double angle = hollow.facing(where) + rand.between(-0.12, 0.12);
        double distance = hollow.radius(angle) * rand.between(0.6, 0.72);
        this.x = hollow.x + (int) Math.round(Math.cos(angle) * distance);
        this.z = hollow.z + (int) Math.round(Math.sin(angle) * distance);
        this.rough = new Noise(rand.nextLong());
        this.district = mood.intact() ? -1 : where;
    }

    /** From 0 where all is well to 1 where nothing is left. */
    double damage(int atX, int atZ) {
        double distance = Math.hypot(atX - x, atZ - z);
        if (mood.intact() || distance > reach * 1.4) {
            return 0;
        }
        return Math.clamp((1.12 - distance / reach + rough.fractal(atX / 15.0, atZ / 15.0, 2) * 0.45) * 1.3, 0, 1);
    }

    /** Height of the rubble on the ground. */
    int rubble(int atX, int atZ) {
        double damage = damage(atX, atZ);
        return damage < 0.3 ? 0 : (int) Math.round((damage - 0.3) * (13 + rough.fractal(atX / 5.0, atZ / 5.0, 2) * 11));
    }

    /** How much of the roof is missing, in layers. */
    int hole(int atX, int atZ) {
        double damage = damage(atX, atZ);
        return damage < 0.45 ? 0 : (int) Math.round((damage - 0.45) * 7);
    }

    /** The higher up and the closer to the middle, the less is left. */
    boolean isGone(HiddenLot lot, int atX, int y, int atZ) {
        double damage = damage(atX, atZ);
        if (damage == 0 || !lot.hangs && y < lot.ground - 1) {
            return false;
        }
        double up = Math.max(0, y - lot.ground) / (double) Math.max(8, lot.design.top);
        double ragged = hollow.patch(atX + y * 2, atZ - y) * 0.5 + hollow.roll(atX, y / 2, atZ) * 0.22;
        return damage * (0.75 + up * 1.1) > 0.35 + ragged;
    }
}
