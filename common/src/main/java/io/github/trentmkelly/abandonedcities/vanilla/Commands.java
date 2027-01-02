package io.github.trentmkelly.abandonedcities.vanilla;

import com.mojang.brigadier.CommandDispatcher;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.CityCommand;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.commands.CommandPermissionLevels;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.network.chat.Component;

import static net.minecraft.commands.Commands.hasPermission;
import static net.minecraft.commands.Commands.literal;

/** See {@link CityCommand}. */
public final class Commands {

    private Commands() {
    }

    public static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
        dispatcher.register(literal(AbandonedCities.MOD_ID).requires(hasPermission(CommandPermissionLevels.LEVEL_GAMEMASTERS)).executes(context -> search(context.getSource())));
    }

    private static int search(CommandSourceStack source) {
        CityWorld cities = Cities.of(source.getLevel());
        if (cities == null) {
            source.sendFailure(Component.literal("There are no cities in this dimension"));
            return 0;
        }
        CityCommand.search(cities, (int) source.getPosition().x, (int) source.getPosition().z, source.getServer(),
                line -> source.sendSuccess(() -> Component.literal(line), false));
        return 1;
    }
}
