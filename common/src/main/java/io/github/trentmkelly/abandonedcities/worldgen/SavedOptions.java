package io.github.trentmkelly.abandonedcities.worldgen;

import com.google.gson.FieldNamingPolicy;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonObject;
import com.google.gson.JsonParseException;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.platform.Platform;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.level.storage.LevelResource;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Each world keeps the options it was created with, because changing them would move every city. New worlds take them
 * from their game rules, and those start out as the config file says.
 */
final class SavedOptions {

    private static final Gson GSON = new GsonBuilder().setPrettyPrinting()
            .setFieldNamingPolicy(FieldNamingPolicy.LOWER_CASE_WITH_UNDERSCORES).create();
    private static final String FILE = "abandonedcities.json";
    private static final String COMMENT = "What the game rules of new worlds start with. Spacing is the average distance between cities in blocks: "
            + "2000 is common, 4000 is somewhat rare, 10000 is very rare. The size of a Nether city is the largest radius it can have.";
    /** Part of a world's file. Either the options of the Nether, or false if it has no cities. */
    private static final String NETHER = "nether";
    /** The same for the sea, but only a distance, which is 0 for none. */
    private static final String SUNKEN = "sunken_spacing";
    private static final String HIDDEN = "hidden_spacing";
    /** Like {@link #NETHER}. */
    private static final String END = "end";

    /** What the config file holds. Anything may be missing from a file that an older version wrote. */
    private record Config(String comment, Integer citySpacing, Boolean towns, Boolean villagerOutposts, Boolean pillagerOutposts, Boolean vanillaVillages,
                          Boolean netherCities, Integer netherCitySpacing, Integer netherCitySize, Boolean sunkenCities, Integer sunkenCitySpacing,
                          Boolean hiddenCities, Integer hiddenCitySpacing, Boolean hiddenCitiesJustLeft, Boolean repairableSun,
                          Boolean endCities, Integer endCitySpacing, Boolean mendableEndCities, Boolean vanillaEndCities) {
    }

    /** What the game rules of a new world start with. */
    record Defaults(int citySpacing, boolean towns, boolean villagerOutposts, boolean pillagerOutposts, boolean vanillaVillages, boolean netherCities, int netherCitySpacing, int netherCitySize,
                    boolean sunkenCities, int sunkenCitySpacing, boolean hiddenCities, int hiddenCitySpacing, boolean hiddenCitiesJustLeft, boolean repairableSun,
                    boolean endCities, int endCitySpacing, boolean mendableEndCities, boolean vanillaEndCities) {
    }

    private SavedOptions() {
    }

    /** Null if this world was made without cities in that realm. */
    static WorldOptions load(ServerLevel level, Realm realm) {
        Path file = level.getServer().getWorldPath(LevelResource.ROOT).resolve(FILE);
        // All dimensions may ask at the same time, and share a file
        synchronized (SavedOptions.class) {
            JsonObject saved = Files.exists(file) ? read(file, JsonObject.class) : null;
            GameRules rules = level.getGameRules();
            if (saved == null) {
                WorldOptions options = WorldOptions.withSpacing(rules.get(CityRules.CITY_SPACING));
                if (!rules.get(CityRules.TOWNS)) {
                    options = options.withoutTowns();
                }
                // Worlds from before there were outposts have neither in their file, and stay without them
                options = options.withOutposts(rules.get(CityRules.VILLAGER_OUTPOSTS), rules.get(CityRules.PILLAGER_OUTPOSTS)).withSunken(sunkenSpacing(rules)).withHidden(hiddenSpacing(rules));
                saved = GSON.toJsonTree(options).getAsJsonObject();
                write(file, saved);
                AbandonedCities.LOG.info("New world: cities about {} blocks apart, {} towns", options.citySpacing(), options.townChance() > 0 ? "with" : "without");
            }
            if (!saved.has(SUNKEN)) {
                // Made before there were any. They are too far out to be in anybody's way
                saved.addProperty(SUNKEN, sunkenSpacing(rules));
                write(file, saved);
            }
            if (!saved.has(HIDDEN)) {
                saved.addProperty(HIDDEN, hiddenSpacing(rules));
                write(file, saved);
            }
            if (!saved.has(NETHER)) {
                if (rules.get(CityRules.NETHER_CITIES)) {
                    WorldOptions options = WorldOptions.forNether(rules.get(CityRules.NETHER_CITY_SPACING), rules.get(CityRules.NETHER_CITY_SIZE));
                    saved.add(NETHER, GSON.toJsonTree(options));
                    AbandonedCities.LOG.info("Nether cities about {} blocks apart", options.citySpacing());
                } else {
                    saved.addProperty(NETHER, false);
                }
                write(file, saved);
            }
            if (!saved.has(END)) {
                if (rules.get(CityRules.END_CITIES)) {
                    WorldOptions options = WorldOptions.forEnd(rules.get(CityRules.END_CITY_SPACING));
                    saved.add(END, GSON.toJsonTree(options));
                    AbandonedCities.LOG.info("Cities in the End about {} blocks apart", options.citySpacing());
                } else {
                    saved.addProperty(END, false);
                }
                write(file, saved);
            }
            if (realm == Realm.OVERWORLD) {
                return parse(file, saved, WorldOptions.class);
            }
            String part = realm == Realm.NETHER ? NETHER : END;
            return saved.get(part).isJsonObject() ? parse(file, saved.getAsJsonObject(part), WorldOptions.class) : null;
        }
    }

    private static int sunkenSpacing(GameRules rules) {
        return rules.get(CityRules.SUNKEN_CITIES) ? rules.get(CityRules.SUNKEN_CITY_SPACING) : 0;
    }

    private static int hiddenSpacing(GameRules rules) {
        return rules.get(CityRules.HIDDEN_CITIES) ? rules.get(CityRules.HIDDEN_CITY_SPACING) : 0;
    }

    /** Reads the config file, and adds whatever is missing from it. */
    static Defaults defaults() {
        Path file = Platform.INSTANCE.configFolder().resolve(FILE);
        Config old = Files.exists(file) ? read(file, Config.class) : new Config(null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null);
        Defaults defaults = new Defaults(
                old.citySpacing != null ? within(old.citySpacing, CityRules.LEAST_SPACING, CityRules.MOST_SPACING) : WorldOptions.DEFAULT.citySpacing(),
                old.towns == null || old.towns,
                old.villagerOutposts == null || old.villagerOutposts,
                old.pillagerOutposts == null || old.pillagerOutposts,
                old.vanillaVillages == null || old.vanillaVillages,
                old.netherCities == null || old.netherCities,
                old.netherCitySpacing != null ? within(old.netherCitySpacing, CityRules.LEAST_SPACING, CityRules.MOST_SPACING) : 2400,
                old.netherCitySize != null ? within(old.netherCitySize, CityRules.LEAST_SIZE, CityRules.MOST_SIZE) : 420,
                old.sunkenCities == null || old.sunkenCities,
                old.sunkenCitySpacing != null ? within(old.sunkenCitySpacing, CityRules.LEAST_SUNKEN_SPACING, CityRules.MOST_SUNKEN_SPACING) : WorldOptions.SUNKEN_SPACING,
                old.hiddenCities == null || old.hiddenCities,
                old.hiddenCitySpacing != null ? within(old.hiddenCitySpacing, CityRules.LEAST_SUNKEN_SPACING, CityRules.MOST_SUNKEN_SPACING) : WorldOptions.HIDDEN_SPACING,
                old.hiddenCitiesJustLeft == null || old.hiddenCitiesJustLeft,
                old.repairableSun == null || old.repairableSun,
                old.endCities == null || old.endCities,
                old.endCitySpacing != null ? within(old.endCitySpacing, CityRules.LEAST_END_SPACING, CityRules.MOST_SUNKEN_SPACING) : WorldOptions.END_SPACING,
                old.mendableEndCities == null || old.mendableEndCities,
                old.vanillaEndCities == null || old.vanillaEndCities);
        Config now = new Config(COMMENT, defaults.citySpacing, defaults.towns, defaults.villagerOutposts, defaults.pillagerOutposts,
                defaults.vanillaVillages, defaults.netherCities, defaults.netherCitySpacing, defaults.netherCitySize, defaults.sunkenCities, defaults.sunkenCitySpacing,
                defaults.hiddenCities, defaults.hiddenCitySpacing, defaults.hiddenCitiesJustLeft, defaults.repairableSun,
                defaults.endCities, defaults.endCitySpacing, defaults.mendableEndCities, defaults.vanillaEndCities);
        if (!now.equals(old)) {
            write(file, now);
        }
        return defaults;
    }

    private static int within(int value, int least, int most) {
        return Math.max(least, Math.min(most, value));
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

    private static <T> T parse(Path file, JsonObject json, Class<T> type) {
        try {
            return GSON.fromJson(json, type);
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
