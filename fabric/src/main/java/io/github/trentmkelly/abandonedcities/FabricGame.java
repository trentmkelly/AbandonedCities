package io.github.trentmkelly.abandonedcities;

import io.github.trentmkelly.abandonedcities.vanilla.VanillaGame;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.SharedConstants;

import java.nio.file.Path;

public final class FabricGame extends VanillaGame {

    @Override
    public String name() {
        return "Fabric " + SharedConstants.getCurrentVersion().name();
    }

    @Override
    public Path configFolder() {
        return FabricLoader.getInstance().getConfigDir();
    }
}
