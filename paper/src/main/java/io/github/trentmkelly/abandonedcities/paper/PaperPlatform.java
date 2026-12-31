package io.github.trentmkelly.abandonedcities.paper;

import io.github.trentmkelly.abandonedcities.platform.Platform;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import io.github.trentmkelly.abandonedcities.worldgen.SavedOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import org.bukkit.Bukkit;
import org.bukkit.craftbukkit.generator.CustomChunkGenerator;
import org.bukkit.plugin.java.JavaPlugin;

import java.nio.file.Path;

public final class PaperPlatform implements Platform {
    @Override
    public String name() {
        return "Paper";
    }

    @Override
    public boolean isModLoaded(String name) {
        return Bukkit.getPluginManager().isPluginEnabled(name);
    }

    @Override
    public Path configFolder() {
        return JavaPlugin.getPlugin(CitiesPlugin.class).getDataFolder().toPath();
    }

    @Override
    public CityWorld.Keeper keeper(ServerLevel level, RandomState random) {
        return level.getWorld().getGenerator() instanceof CityGenerator generator ? generator : null;
    }

    @Override
    public ChunkGenerator terrainGenerator(ServerLevel level) {
        return ((CustomChunkGenerator) level.getChunkSource().getGenerator()).getDelegate();
    }

    @Override
    public SavedOptions.Settings settings(ServerLevel level) {
        return ((CityGenerator) level.getWorld().getGenerator()).settings;
    }

    @Override
    public String block(String name) {
        return switch (name) {
            case "abandonedcities:crystal_socket[filled=false]" -> "minecraft:reinforced_deepslate";
            case "abandonedcities:crystal_socket[filled=true]" -> "minecraft:pearlescent_froglight";
            default -> name;
        };
    }
}
