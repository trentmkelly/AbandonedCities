package io.github.trentmkelly.abandonedcities.planner;

/** A main road between two cities. */
public record Highway(City from, City to, Road road) {
}
