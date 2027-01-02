package io.github.trentmkelly.abandonedcities.worldgen;

import com.google.gson.FieldNamingPolicy;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonObject;
import com.google.gson.JsonParseException;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.function.ToIntFunction;

/** Each world keeps the options it was created with, because changing them would move every city. New worlds take them from their game rules. */
final class SavedOptions {

    private static final Gson GSON = new GsonBuilder().setFieldNamingPolicy(FieldNamingPolicy.LOWER_CASE_WITH_UNDERSCORES).create();
    /** Part of a world's file. Either the options of the Nether, or false if it has no cities. */
    private static final String NETHER = "nether";
    /** The same for the sea, but only a distance, which is 0 for none. */
    private static final String SUNKEN = "sunken_spacing";
    private static final String HIDDEN = "hidden_spacing";
    /** Like {@link #NETHER}. */
    private static final String END = "end";

    private SavedOptions() {
    }

    /** Null if this world was made without cities in that realm. */
    static WorldOptions load(Path folder, ToIntFunction<Rule> rules, Realm realm) {
        Path file = folder.resolve(Config.FILE);
        // All dimensions may ask at the same time, and share a file
        synchronized (SavedOptions.class) {
            JsonObject saved = Files.exists(file) ? Config.read(file) : null;
            if (saved == null) {
                WorldOptions options = WorldOptions.withSpacing(rules.applyAsInt(Rule.CITY_SPACING));
                if (!is(rules, Rule.TOWNS)) {
                    options = options.withoutTowns();
                }
                // Worlds from before there were outposts or megastructures have neither in their file, and stay without them
                options = options.withOutposts(is(rules, Rule.VILLAGER_OUTPOSTS), is(rules, Rule.PILLAGER_OUTPOSTS))
                        .withSunken(spacing(rules, Rule.SUNKEN_CITIES, Rule.SUNKEN_CITY_SPACING)).withHidden(spacing(rules, Rule.HIDDEN_CITIES, Rule.HIDDEN_CITY_SPACING))
                        .withSites(spacing(rules, Rule.MEGASTRUCTURES, Rule.MEGASTRUCTURE_SPACING));
                saved = GSON.toJsonTree(options).getAsJsonObject();
                Config.write(file, saved);
                AbandonedCities.LOG.info("New world: cities about {} blocks apart, {} towns", options.citySpacing(), options.townChance() > 0 ? "with" : "without");
            }
            if (!saved.has(SUNKEN)) {
                // Made before there were any. They are too far out to be in anybody's way
                saved.addProperty(SUNKEN, spacing(rules, Rule.SUNKEN_CITIES, Rule.SUNKEN_CITY_SPACING));
                Config.write(file, saved);
            }
            if (!saved.has(HIDDEN)) {
                saved.addProperty(HIDDEN, spacing(rules, Rule.HIDDEN_CITIES, Rule.HIDDEN_CITY_SPACING));
                Config.write(file, saved);
            }
            if (!saved.has(NETHER)) {
                if (is(rules, Rule.NETHER_CITIES)) {
                    WorldOptions options = WorldOptions.forNether(rules.applyAsInt(Rule.NETHER_CITY_SPACING), rules.applyAsInt(Rule.NETHER_CITY_SIZE));
                    saved.add(NETHER, GSON.toJsonTree(options));
                    AbandonedCities.LOG.info("Nether cities about {} blocks apart", options.citySpacing());
                } else {
                    saved.addProperty(NETHER, false);
                }
                Config.write(file, saved);
            }
            if (!saved.has(END)) {
                if (is(rules, Rule.END_CITIES)) {
                    WorldOptions options = WorldOptions.forEnd(rules.applyAsInt(Rule.END_CITY_SPACING));
                    saved.add(END, GSON.toJsonTree(options));
                    AbandonedCities.LOG.info("Cities in the End about {} blocks apart", options.citySpacing());
                } else {
                    saved.addProperty(END, false);
                }
                Config.write(file, saved);
            }
            if (realm == Realm.OVERWORLD) {
                return parse(file, saved);
            }
            String part = realm == Realm.NETHER ? NETHER : END;
            return saved.get(part).isJsonObject() ? parse(file, saved.getAsJsonObject(part)) : null;
        }
    }

    private static boolean is(ToIntFunction<Rule> rules, Rule rule) {
        return rules.applyAsInt(rule) != 0;
    }

    private static int spacing(ToIntFunction<Rule> rules, Rule any, Rule spacing) {
        return is(rules, any) ? rules.applyAsInt(spacing) : 0;
    }

    private static WorldOptions parse(Path file, JsonObject json) {
        try {
            return GSON.fromJson(json, WorldOptions.class);
        } catch (JsonParseException e) {
            throw new IllegalStateException("Cannot read " + file, e);
        }
    }
}
