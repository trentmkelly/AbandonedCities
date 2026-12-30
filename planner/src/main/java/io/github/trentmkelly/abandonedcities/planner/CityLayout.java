package io.github.trentmkelly.abandonedcities.planner;

import java.util.List;

/** Everything needed to build a city. */
public record CityLayout(CityPlan plan, List<Street> streets, LotMap lots, Subway subway) {

    public CityLayout {
        streets = List.copyOf(streets);
    }
}
