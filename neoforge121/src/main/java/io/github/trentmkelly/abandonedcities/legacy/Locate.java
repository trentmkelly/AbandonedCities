package io.github.trentmkelly.abandonedcities.legacy;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.CityCommand;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.Util;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.network.chat.Component;

import java.util.concurrent.CompletableFuture;
import java.util.function.Consumer;

/** A cold highway search can take longer than the 1.21.1 network timeout.
 * Only the planner runs on a worker. Keep command feedback on the server thread. */
public final class Locate {
    private Locate() {}

    public static int start(CommandSourceStack source, CityWorld cities, int x, int z, Consumer<String> output) {
        var server = source.getServer();
        source.sendSuccess(() -> Component.literal("Looking for nearby cities…"), false);
        CompletableFuture.runAsync(() -> CityCommand.describe(cities, x, z,
                line -> server.execute(() -> output.accept(line))), Util.backgroundExecutor())
                .whenCompleteAsync((unused, error) -> {
                    if (error != null) {
                        AbandonedCities.LOG.error("Could not locate cities", error);
                        source.sendFailure(Component.literal("Could not locate cities"));
                    }
                }, server);
        return 1;
    }
}
