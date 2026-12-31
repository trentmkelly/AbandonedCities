package io.github.trentmkelly.abandonedcities.builder;

/**
 * The state in which players find a city.
 *
 * @param intact  true if nothing in it is broken
 * @param recent  true if its people left only minutes ago. Only cities below the ground make a difference between the two
 */
public record Mood(boolean intact, boolean recent) {
}
