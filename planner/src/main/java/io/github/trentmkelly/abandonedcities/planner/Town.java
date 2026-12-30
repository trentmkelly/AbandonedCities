package io.github.trentmkelly.abandonedcities.planner;

/** A small settlement between the cities. */
public record Town(int cellX, int cellZ, int x, int z, int radius, String name) {
}
