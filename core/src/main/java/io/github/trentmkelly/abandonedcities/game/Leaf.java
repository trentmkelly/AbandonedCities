package io.github.trentmkelly.abandonedcities.game;

import io.github.trentmkelly.abandonedcities.map.OpenSheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap;

import java.util.List;

/** One of our maps, as somebody carries it. */
public interface Leaf {

    /** What is on top, or null if it was never unfolded. */
    OpenSheet sheet();

    void turnTo(OpenSheet sheet);

    /** Which of the game's numbered maps it shows, or -1. */
    int number();

    void show(int number);

    /** Lays the symbols of these places over the map. */
    void mark(CityMap map, CityMap.Sheet sheet);

    void title(Text title);

    void notes(List<Text> lines);
}
