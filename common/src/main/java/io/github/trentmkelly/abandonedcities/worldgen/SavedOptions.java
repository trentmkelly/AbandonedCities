package io.github.trentmkelly.abandonedcities.worldgen;

import com.google.gson.FieldNamingPolicy;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonParseException;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.platform.Platform;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.storage.LevelResource;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Each world keeps the options it was created with, because changing them would move every city. The config file only
 * decides what new worlds start with.
 */
final class SavedOptions {

    private static final Gson GSON = new GsonBuilder().setPrettyPrinting()
            .setFieldNamingPolicy(FieldNamingPolicy.LOWER_CASE_WITH_UNDERSCORES).create();
    private static final String FILE = "abandonedcities.json";

    /** What the config file holds. */
    private record Defaults(String comment, int citySpacing) {
    }

    private SavedOptions() {
    }

    static WorldOptions load(MinecraftServer server) {
        Path saved = server.getWorldPath(LevelResource.ROOT).resolve(FILE);
        if (Files.exists(saved)) {
            return read(saved, WorldOptions.class);
        }
        WorldOptions options = WorldOptions.withSpacing(defaults().citySpacing);
        write(saved, options);
        AbandonedCities.LOG.info("New world: cities about {} blocks apart", options.citySpacing());
        return options;
    }

    private static Defaults defaults() {
        Path config = Platform.INSTANCE.configFolder().resolve(FILE);
        if (!Files.exists(config)) {
            Defaults defaults = new Defaults("For new worlds only. Average distance between cities in blocks: "
                    + "2000 is common, 4000 is somewhat rare, 10000 is very rare.", WorldOptions.DEFAULT.citySpacing());
            write(config, defaults);
            return defaults;
        }
        return read(config, Defaults.class);
    }

    private static <T> T read(Path file, Class<T> type) {
        try {
            T value = GSON.fromJson(Files.readString(file), type);
            if (value == null) {
                throw new IllegalStateException(file + " is empty");
            }
            return value;
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        } catch (JsonParseException e) {
            throw new IllegalStateException("Cannot read " + file, e);
        }
    }

    private static void write(Path file, Object value) {
        try {
            Files.createDirectories(file.getParent());
            Files.writeString(file, GSON.toJson(value) + "\n");
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
