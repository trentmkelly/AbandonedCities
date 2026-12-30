package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.CityPlan.District;

/**
 * A piece of land between the streets, and what stood on it.
 *
 * @param storeys   above ground; 0 if there is no building
 * @param ground    height the building sits at
 * @param landmark  index into the plan's landmarks, or -1
 */
public record Lot(Use use, District district, int minX, int minZ, int maxX, int maxZ, int area, int storeys, int ground,
                  int landmark) {

    public enum Use { HOUSE, ROW_HOUSE, APARTMENTS, SHOP, OFFICES, WAREHOUSE, PARK, PLAZA, YARD, FIELD, LANDMARK }
}
