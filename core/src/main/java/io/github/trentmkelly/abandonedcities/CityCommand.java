package io.github.trentmkelly.abandonedcities;

import io.github.trentmkelly.abandonedcities.game.Game;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.Identity;
import io.github.trentmkelly.abandonedcities.planner.Outpost;
import io.github.trentmkelly.abandonedcities.planner.Road;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import java.util.function.Consumer;

/** {@code /abandonedcities} lists the nearest cities, towns, outposts and great sites, and what became of them. */
public final class CityCommand {

    private static final int SHOWN = 5;

    private CityCommand() {
    }

    /**
     * Looks for them in the background, because the first search for distant highways can take a while. Needs no live chunks.
     *
     * @param world   the thread that answers belong to
     * @param answer  takes one line at a time
     */
    public static void search(CityWorld cities, int x, int z, Executor world, Consumer<String> answer) {
        CompletableFuture.supplyAsync(() -> describe(cities, x, z), Game.INSTANCE.background()).whenCompleteAsync((lines, error) -> {
            if (error != null) {
                AbandonedCities.LOG.error("Could not look for cities", error);
                answer.accept("Could not look for cities");
            } else if (lines.isEmpty()) {
                answer.accept("There are no cities near here");
            } else {
                lines.forEach(answer);
            }
        }, world);
    }

    static List<String> describe(CityWorld cities, int x, int z) {
        List<String> lines = new ArrayList<>();
        List<City> near = List.of();
        for (int reach = 6000; reach <= 48000 && near.size() < SHOWN; reach *= 2) {
            near = cities.planner().citiesIn(x - reach, z - reach, x + reach, z + reach);
        }
        near.stream().sorted(Comparator.comparingDouble(city -> distance(city, x, z))).limit(SHOWN).forEach(city -> {
            Identity identity = city.identity();
            lines.add("%s at %d, %d (%d blocks away): %s. %s, %s. %s.".formatted(identity.name(),
                    city.x(), city.z(), (int) distance(city, x, z), identity.purpose().name(), identity.material().name(),
                    identity.quirk().name(), identity.ending().name()));
        });
        cities.planner().townsIn(x - 3000, z - 3000, x + 3000, z + 3000).stream()
                .sorted(Comparator.comparingDouble(town -> distance(town.place(), x, z))).limit(SHOWN).forEach(town -> {
                    Identity identity = town.place().identity();
                    Road.Point join = town.access().highway() == null ? null : town.access().highway().road().points().get(town.access().point());
                    lines.add("Town: %s at %d, %d (%d blocks away): %s. %s.%s".formatted(identity.name(),
                            town.x(), town.z(), (int) distance(town.place(), x, z), identity.purpose().name(), identity.ending().name(),
                            join == null ? "" : " Its road leaves the highway at %d, %d.".formatted(join.x(), join.z())));
                });
        cities.planner().highwaysNear(x - 3000, z - 3000, x + 3000, z + 3000).stream().flatMap(highway -> cities.planner().outpostsOn(highway).stream())
                .sorted(Comparator.comparingDouble(outpost -> distance(outpost, x, z))).limit(SHOWN)
                .forEach(outpost -> lines.add("%s at %d, %d (%d blocks away): %s.".formatted(
                        outpost.kind() == Outpost.Kind.BRIDGE ? "Bridge" : "Roadblock", outpost.x(), outpost.z(), (int) distance(outpost, x, z),
                        switch (outpost.holder()) {
                            case VILLAGERS -> "Villagers";
                            case PILLAGERS -> "Pillagers";
                            case NOBODY -> "Nobody";
                        })));
        cities.planner().sitesTouching(x - 6000, z - 6000, x + 6000, z + 6000).stream()
                .sorted(Comparator.comparingDouble(site -> Math.hypot((double) site.x() - x, (double) site.z() - z))).limit(SHOWN)
                .forEach(site -> lines.add("%s at %d, %d (%d blocks away).".formatted(site.kind().title, site.x(), site.z(),
                        (int) Math.hypot((double) site.x() - x, (double) site.z() - z))));
        cities.planner().sunkenTouching(x - 16000, z - 16000, x + 16000, z + 16000).stream()
                .sorted(Comparator.comparingDouble(city -> Math.hypot((double) city.x() - x, (double) city.z() - z))).limit(2)
                .forEach(city -> lines.add("Sunken city at %d, %d (%d blocks away).".formatted(city.x(), city.z(),
                        (int) Math.hypot((double) city.x() - x, (double) city.z() - z))));
        cities.planner().hiddenTouching(x - 12000, z - 12000, x + 12000, z + 12000).stream()
                .sorted(Comparator.comparingDouble(city -> Math.hypot((double) city.x() - x, (double) city.z() - z))).limit(2)
                .forEach(city -> lines.add("Hidden city below %d, %d (%d blocks away), linked to %s.".formatted(city.x(), city.z(),
                        (int) Math.hypot((double) city.x() - x, (double) city.z() - z), city.host().name())));
        cities.planner().brokenTouching(x - 9000, z - 9000, x + 9000, z + 9000).stream()
                .sorted(Comparator.comparingDouble(city -> Math.hypot((double) city.x() - x, (double) city.z() - z))).limit(SHOWN)
                .forEach(city -> lines.add("Broken city at %d, %d (%d blocks away).".formatted(city.x(), city.z(),
                        (int) Math.hypot((double) city.x() - x, (double) city.z() - z))));
        return lines;
    }

    private static double distance(Outpost outpost, int x, int z) {
        return Math.hypot((double) outpost.x() - x, (double) outpost.z() - z);
    }

    private static double distance(City city, int x, int z) {
        return Math.hypot((double) city.x() - x, (double) city.z() - z);
    }
}
