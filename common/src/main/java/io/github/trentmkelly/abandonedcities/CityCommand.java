package io.github.trentmkelly.abandonedcities;

import com.mojang.brigadier.CommandDispatcher;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.Identity;
import io.github.trentmkelly.abandonedcities.planner.Outpost;
import io.github.trentmkelly.abandonedcities.planner.Road;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.commands.CommandPermissionLevels;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;

import java.util.Comparator;
import java.util.List;

/** {@code /abandonedcities} lists the nearest cities, towns and outposts, and what became of them. */
public final class CityCommand {

    private static final int SHOWN = 5;

    private CityCommand() {
    }

    public static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
        dispatcher.register(Commands.literal(AbandonedCities.MOD_ID)
                .requires(Commands.hasPermission(CommandPermissionLevels.LEVEL_GAMEMASTERS))
                .executes(context -> list(context.getSource())));
    }

    private static int list(CommandSourceStack source) {
        CityWorld cities = CityWorld.of(source.getLevel());
        if (cities == null) {
            source.sendFailure(Component.literal("There are no cities in this dimension"));
            return 0;
        }
        int x = (int) source.getPosition().x;
        int z = (int) source.getPosition().z;
        List<City> near = List.of();
        for (int reach = 6000; reach <= 48000 && near.size() < SHOWN; reach *= 2) {
            near = cities.planner().citiesIn(x - reach, z - reach, x + reach, z + reach);
        }
        near.stream().sorted(Comparator.comparingDouble(city -> distance(city, x, z))).limit(SHOWN).forEach(city -> {
            Identity identity = city.identity();
            source.sendSuccess(() -> Component.literal("%s at %d, %d (%d blocks away): %s. %s, %s. %s.".formatted(identity.name(),
                    city.x(), city.z(), (int) distance(city, x, z), identity.purpose().name(), identity.material().name(),
                    identity.quirk().name(), identity.ending().name())), false);
        });
        cities.planner().townsIn(x - 3000, z - 3000, x + 3000, z + 3000).stream()
                .sorted(Comparator.comparingDouble(town -> distance(town.place(), x, z))).limit(SHOWN).forEach(town -> {
                    Identity identity = town.place().identity();
                    Road.Point join = town.access().highway() == null ? null : town.access().highway().road().points().get(town.access().point());
                    source.sendSuccess(() -> Component.literal("Town: %s at %d, %d (%d blocks away): %s. %s.%s".formatted(identity.name(),
                            town.x(), town.z(), (int) distance(town.place(), x, z), identity.purpose().name(), identity.ending().name(),
                            join == null ? "" : " Its road leaves the highway at %d, %d.".formatted(join.x(), join.z()))), false);
                });
        cities.planner().highwaysNear(x - 3000, z - 3000, x + 3000, z + 3000).stream().flatMap(highway -> cities.planner().outpostsOn(highway).stream())
                .sorted(Comparator.comparingDouble(outpost -> distance(outpost, x, z))).limit(SHOWN)
                .forEach(outpost -> source.sendSuccess(() -> Component.literal("%s at %d, %d (%d blocks away): %s.".formatted(
                        outpost.kind() == Outpost.Kind.BRIDGE ? "Bridge" : "Roadblock", outpost.x(), outpost.z(), (int) distance(outpost, x, z),
                        switch (outpost.holder()) {
                            case VILLAGERS -> "Villagers";
                            case PILLAGERS -> "Pillagers";
                            case NOBODY -> "Nobody";
                        })), false));
        cities.planner().sunkenTouching(x - 16000, z - 16000, x + 16000, z + 16000).stream()
                .sorted(Comparator.comparingDouble(city -> Math.hypot((double) city.x() - x, (double) city.z() - z))).limit(2)
                .forEach(city -> source.sendSuccess(() -> Component.literal("Sunken city at %d, %d (%d blocks away).".formatted(city.x(), city.z(),
                        (int) Math.hypot((double) city.x() - x, (double) city.z() - z))), false));
        cities.planner().hiddenTouching(x - 12000, z - 12000, x + 12000, z + 12000).stream()
                .sorted(Comparator.comparingDouble(city -> Math.hypot((double) city.x() - x, (double) city.z() - z))).limit(2)
                .forEach(city -> source.sendSuccess(() -> Component.literal("Hidden city below %d, %d (%d blocks away), linked to %s.".formatted(city.x(), city.z(),
                        (int) Math.hypot((double) city.x() - x, (double) city.z() - z), city.host().name())), false));
        cities.planner().brokenTouching(x - 9000, z - 9000, x + 9000, z + 9000).stream()
                .sorted(Comparator.comparingDouble(city -> Math.hypot((double) city.x() - x, (double) city.z() - z))).limit(SHOWN)
                .forEach(city -> source.sendSuccess(() -> Component.literal("Broken city at %d, %d (%d blocks away).".formatted(city.x(), city.z(),
                        (int) Math.hypot((double) city.x() - x, (double) city.z() - z))), false));
        return near.size();
    }

    private static double distance(Outpost outpost, int x, int z) {
        return Math.hypot((double) outpost.x() - x, (double) outpost.z() - z);
    }

    private static double distance(City city, int x, int z) {
        return Math.hypot((double) city.x() - x, (double) city.z() - z);
    }
}
