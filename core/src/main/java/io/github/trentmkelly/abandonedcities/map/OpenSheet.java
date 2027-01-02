package io.github.trentmkelly.abandonedcities.map;

import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Style;

import java.util.List;
import java.util.Map;

/** One sheet of the map of the city whose centre is at this position. For regional maps, that is the middle of the sheet. */
public record OpenSheet(int cityX, int cityZ, Sheet sheet) {

    OpenSheet turnedTo(Sheet other) {
        return new OpenSheet(cityX, cityZ, other);
    }

    /** As it is saved with an item. */
    public Map<String, Integer> save() {
        return Map.of("city_x", cityX, "city_z", cityZ, "style", sheet.style().ordinal(), "x", sheet.centreX(), "z", sheet.centreZ(), "scale", sheet.scale());
    }

    /** Null if this is no sheet, such as when somebody made it up in a command. */
    public static OpenSheet load(Map<String, Integer> saved) {
        int style = saved.getOrDefault("style", -1);
        int scale = saved.getOrDefault("scale", -1);
        if (!saved.keySet().containsAll(List.of("city_x", "city_z", "x", "z")) || style < 0 || style >= Style.values().length || scale < 0 || scale > CityMap.WIDEST) {
            return null;
        }
        return new OpenSheet(saved.get("city_x"), saved.get("city_z"), new Sheet(Style.values()[style], saved.get("x"), saved.get("z"), scale));
    }
}
