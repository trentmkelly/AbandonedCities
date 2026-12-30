package io.github.trentmkelly.abandonedcities;

import net.fabricmc.api.ModInitializer;

public final class AbandonedCitiesFabric implements ModInitializer {

    @Override
    public void onInitialize() {
        AbandonedCities.init();
    }
}
