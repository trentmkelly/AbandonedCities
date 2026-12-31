package io.github.trentmkelly.abandonedcities.platform;

import io.github.trentmkelly.abandonedcities.map.MapMedia;
import io.github.trentmkelly.abandonedcities.sun.SunItems;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import io.github.trentmkelly.abandonedcities.worldgen.SavedOptions;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.storage.LevelResource;

import java.nio.file.Path;
import java.util.ServiceLoader;

/** The few things that differ between loaders. Each loader registers its implementation in META-INF/services. */
public interface Platform extends MapMedia {

    Platform INSTANCE = ServiceLoader.load(Platform.class, Platform.class.getClassLoader())
            .findFirst()
            .orElseThrow(() -> new IllegalStateException("No Platform implementation found"));

    String name();

    boolean isModLoaded(String modId);

    Path configFolder();

    default Path worldFolder(ServerLevel level) {
        return level.getServer().getWorldPath(LevelResource.ROOT);
    }

    /** One cache per dimension. Returning null opts a world out entirely. */
    default CityWorld.Keeper keeper(ServerLevel level, RandomState random) {
        return (CityWorld.Keeper) (Object) random;
    }

    default ChunkGenerator terrainGenerator(ServerLevel level) {
        return level.getChunkSource().getGenerator();
    }

    default SavedOptions.Settings settings(ServerLevel level) {
        return SavedOptions.fromRules(level.getGameRules());
    }

    default void socket(ChunkAccess chunk, BlockPos pos) {
    }

    default ItemStack warmCrystal() {
        return new ItemStack(SunItems.crystal());
    }

    default String block(String name) {
        return name;
    }
}
