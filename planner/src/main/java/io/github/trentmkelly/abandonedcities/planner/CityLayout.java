package io.github.trentmkelly.abandonedcities.planner;

import java.util.List;

/**
 * Everything needed to build a city.
 *
 * @param cavern  the hollow it stands in, or null under the open sky
 */
public record CityLayout(CityPlan plan, List<Street> streets, LotMap lots, Subway subway, Cavern cavern) {

    public CityLayout {
        streets = List.copyOf(streets);
    }
}
