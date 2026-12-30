package io.github.trentmkelly.abandonedcities.planner;

import java.util.List;
import java.util.Map;

/**
 * One option for one aspect of a city's identity, loaded from data.
 *
 * @param weight    how common it is among the options that fit
 * @param requires  site properties it needs, as [min, max] ranges
 * @param favours   ids of traits already chosen that make this one more (or less) likely, with multipliers
 * @param values    numbers specific to the kind of trait
 * @param colour    how to draw it on a preview map
 * @param names     name patterns, where {n} is a generated place name
 */
public record Trait(String id, String name, double weight, Map<String, double[]> requires, Map<String, Double> favours,
                    Map<String, Double> values, String colour, List<String> names) {

    public Trait {
        requires = requires == null ? Map.of() : requires;
        favours = favours == null ? Map.of() : favours;
        values = values == null ? Map.of() : values;
        names = names == null ? List.of() : List.copyOf(names);
    }

    public double value(String key, double fallback) {
        return values.getOrDefault(key, fallback);
    }

    static double weightFor(double weight, Map<String, Double> favours, Iterable<String> chosen) {
        for (String id : chosen) {
            weight *= favours.getOrDefault(id, 1.0);
        }
        return weight;
    }
}
