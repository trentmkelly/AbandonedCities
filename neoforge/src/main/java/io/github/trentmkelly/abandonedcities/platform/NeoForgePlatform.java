package io.github.trentmkelly.abandonedcities.platform;

import net.neoforged.fml.ModList;

public final class NeoForgePlatform implements Platform {

    @Override
    public String name() {
        return "NeoForge";
    }

    @Override
    public boolean isModLoaded(String modId) {
        return ModList.get().isLoaded(modId);
    }
}
