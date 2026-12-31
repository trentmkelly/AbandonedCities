package io.github.trentmkelly.abandonedcities.planner;

/**
 * Something that people built on a highway after the cities fell.
 *
 * @param holder   who is there now
 * @param from     where it begins, as a distance along the highway
 * @param to       where it ends
 * @param x        its middle
 * @param luck     decides how it looks
 */
public record Outpost(Kind kind, Holder holder, Highway highway, double from, double to, int x, int z, long luck) {

    public enum Holder { VILLAGERS, PILLAGERS, NOBODY }

    public enum Kind {
        /** Huts on both sides of a bridge. */
        BRIDGE,
        /** A wreck across the road, with or without somebody behind it. */
        ROADBLOCK
    }
}
