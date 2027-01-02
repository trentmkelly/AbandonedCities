package io.github.trentmkelly.abandonedcities.game;

/**
 * Somebody who lives in a city from the moment it is built. Never goes away when nobody is near.
 *
 * @param facing   in degrees
 * @param kind     such as {@code villager}
 * @param job      what a villager does, or {@code none}
 * @param holds    an item, or null
 * @param post     where a guard stays close to: x, y and z, or null
 * @param beat     how far guards stray from there, in blocks
 * @param variant  how a cat or parrot looks, or null
 */
public record Resident(double x, double y, double z, float facing, String kind, String job, String holds, int[] post, int beat, String variant) {
}
