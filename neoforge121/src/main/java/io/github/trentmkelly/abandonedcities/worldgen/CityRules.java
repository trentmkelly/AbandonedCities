package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import net.minecraft.world.level.GameRules;

/** 1.21.1 has a single global rule table, registered once before level creation. */
public final class CityRules {
    static final int LEAST_SPACING = 800;
    static final int MOST_SPACING = 30000;
    static final int LEAST_SIZE = 120;
    static final int MOST_SIZE = 600;
    static final int LEAST_SUNKEN_SPACING = 4000;
    static final int MOST_SUNKEN_SPACING = 60000;
    static final int LEAST_END_SPACING = 2500;

    private static final SavedOptions.Settings DEFAULTS = SavedOptions.defaults();

    interface Rule<T> { T read(GameRules rules); }

    static final Rule<Boolean> RUINED_CITIES = yesOrNo("ruined_cities", DEFAULTS.ruinedCities());
    static final Rule<Integer> CITY_SPACING = number("city_spacing", DEFAULTS.citySpacing(), LEAST_SPACING, MOST_SPACING);
    static final Rule<Boolean> TOWNS = yesOrNo("towns", DEFAULTS.towns());
    static final Rule<Boolean> VILLAGER_OUTPOSTS = yesOrNo("villager_outposts", DEFAULTS.villagerOutposts());
    static final Rule<Boolean> PILLAGER_OUTPOSTS = yesOrNo("pillager_outposts", DEFAULTS.pillagerOutposts());
    static final Rule<Boolean> VANILLA_VILLAGES = yesOrNo("vanilla_villages", DEFAULTS.vanillaVillages());
    static final Rule<Boolean> NETHER_CITIES = yesOrNo("nether_cities", DEFAULTS.netherCities());
    static final Rule<Integer> NETHER_CITY_SPACING = number("nether_city_spacing", DEFAULTS.netherCitySpacing(), LEAST_SPACING, MOST_SPACING);
    static final Rule<Integer> NETHER_CITY_SIZE = number("nether_city_size", DEFAULTS.netherCitySize(), LEAST_SIZE, MOST_SIZE);
    static final Rule<Boolean> SUNKEN_CITIES = yesOrNo("sunken_cities", DEFAULTS.sunkenCities());
    static final Rule<Integer> SUNKEN_CITY_SPACING = number("sunken_city_spacing", DEFAULTS.sunkenCitySpacing(), LEAST_SUNKEN_SPACING, MOST_SUNKEN_SPACING);
    static final Rule<Boolean> HIDDEN_CITIES = yesOrNo("hidden_cities", DEFAULTS.hiddenCities());
    static final Rule<Integer> HIDDEN_CITY_SPACING = number("hidden_city_spacing", DEFAULTS.hiddenCitySpacing(), LEAST_SUNKEN_SPACING, MOST_SUNKEN_SPACING);
    static final Rule<Boolean> JUST_LEFT = yesOrNo("hidden_cities_just_left", DEFAULTS.hiddenCitiesJustLeft());
    static final Rule<Boolean> REPAIRABLE_SUN = yesOrNo("repairable_sun", DEFAULTS.repairableSun());
    static final Rule<Boolean> END_CITIES = yesOrNo("end_cities", DEFAULTS.endCities());
    static final Rule<Integer> END_CITY_SPACING = number("end_city_spacing", DEFAULTS.endCitySpacing(), LEAST_END_SPACING, MOST_SUNKEN_SPACING);
    static final Rule<Boolean> MENDABLE_END_CITIES = yesOrNo("mendable_end_cities", DEFAULTS.mendableEndCities());
    static final Rule<Boolean> VANILLA_END_CITIES = yesOrNo("vanilla_end_cities", DEFAULTS.vanillaEndCities());

    private CityRules() {}

    public static void register() {
        // Loading this class registers the keys.
    }

    static <T> T read(GameRules rules, Rule<T> rule) {
        return rule.read(rules);
    }

    private static Rule<Boolean> yesOrNo(String name, boolean value) {
        var key = GameRules.register(AbandonedCities.MOD_ID + ":" + name, GameRules.Category.MISC, GameRules.BooleanValue.create(value));
        return rules -> rules.getBoolean(key);
    }

    private static Rule<Integer> number(String name, int value, int min, int max) {
        var key = GameRules.register(AbandonedCities.MOD_ID + ":" + name, GameRules.Category.MISC, GameRules.IntegerValue.create(value));
        return rules -> Math.clamp(rules.getInt(key), min, max);
    }
}
