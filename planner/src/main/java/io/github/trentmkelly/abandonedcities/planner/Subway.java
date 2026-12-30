package io.github.trentmkelly.abandonedcities.planner;

import io.github.trentmkelly.abandonedcities.planner.Street.Vec;

import java.util.List;

/** A city's underground railway. Small and poor cities have none, and then there are no lines. */
public record Subway(List<Station> stations, List<Line> lines) {

    public static final Subway NONE = new Subway(List.of(), List.of());

    public record Station(String name, int x, int z) {
    }

    /**
     * @param stops  indexes into the stations, in order
     * @param track  the centre line of the tunnel
     */
    public record Line(String name, String colour, List<Integer> stops, List<Vec> track) {
    }

    /** True if more than one line stops here. */
    public boolean isInterchange(int station) {
        return lines.stream().filter(line -> line.stops().contains(station)).count() > 1;
    }
}
