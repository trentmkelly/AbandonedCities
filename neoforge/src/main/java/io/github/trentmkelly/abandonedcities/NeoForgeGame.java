package io.github.trentmkelly.abandonedcities;

import io.github.trentmkelly.abandonedcities.vanilla.VanillaGame;
import net.minecraft.SharedConstants;
import net.neoforged.fml.loading.FMLPaths;

import java.nio.file.Path;

public final class NeoForgeGame extends VanillaGame {

    @Override
    public String name() {
        return "NeoForge " + SharedConstants.getCurrentVersion().name();
    }

    @Override
    public Path configFolder() {
        return FMLPaths.CONFIGDIR.get();
    }
}
