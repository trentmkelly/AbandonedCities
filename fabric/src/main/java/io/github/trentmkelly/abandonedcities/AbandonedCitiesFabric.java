package io.github.trentmkelly.abandonedcities;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;

public final class AbandonedCitiesFabric implements ModInitializer {

    @Override
    public void onInitialize() {
        AbandonedCities.init();
        CommandRegistrationCallback.EVENT.register((dispatcher, context, environment) -> CityCommand.register(dispatcher));
    }
}
