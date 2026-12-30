package io.github.trentmkelly.abandonedcities.planner;

import java.util.Map;

/**
 * A kind of specialty building. Cities may have it, but nothing is guaranteed.
 *
 * @param tier       everyday civic building, part of the city's trade, or a rare wonder
 * @param chance     chance that a city it suits has one
 * @param minRadius  smallest city that would have it
 * @param perRadius  allows another for every this many blocks of city radius; 0 means at most one
 * @param size       width of the plot, in blocks
 * @param siting     where in the city it wants to be
 * @param requires   site properties it needs, as [min, max] ranges
 * @param favours    trait ids that multiply the chance; 0 rules it out
 */
public record LandmarkType(String id, String name, Tier tier, double chance, int minRadius, int perRadius, int size,
                           Siting siting, Map<String, double[]> requires, Map<String, Double> favours) {

    public enum Tier { CIVIC, TRADE, WONDER }

    public enum Siting { CENTRE, HILLTOP, WATERFRONT, GATE, INDUSTRIAL, NEIGHBOURHOOD, EDGE }

    public LandmarkType {
        requires = requires == null ? Map.of() : requires;
        favours = favours == null ? Map.of() : favours;
        if (tier == null || siting == null || size <= 0) {
            throw new IllegalArgumentException("Landmark '" + id + "' needs a tier, a siting and a size");
        }
    }
}
