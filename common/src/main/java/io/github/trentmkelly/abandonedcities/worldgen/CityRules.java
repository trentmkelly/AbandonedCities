package io.github.trentmkelly.abandonedcities.worldgen;

import com.mojang.serialization.Codec;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import net.minecraft.advancements.predicates.MinMaxBounds;
import net.minecraft.commands.arguments.BooleanArgument;
import net.minecraft.commands.arguments.IntegerArgument;
import net.minecraft.resources.Identifier;
import net.minecraft.world.flag.FeatureFlagSet;
import net.minecraft.world.level.gamerules.GameRule;
import net.minecraft.world.level.gamerules.GameRuleCategory;
import net.minecraft.world.level.gamerules.GameRuleType;
import net.minecraft.world.level.gamerules.GameRuleTypeVisitor;

import java.util.Map;

/**
 * Game rules, because players can set those on the screen that creates a world. Where cities are is settled the first
 * time a world is opened; only {@link #RUINED_CITIES}, {@link #JUST_LEFT}, {@link #REPAIRABLE_SUN},
 * {@link #MENDABLE_END_CITIES}, {@link #VANILLA_VILLAGES} and {@link #VANILLA_END_CITIES} can still be changed later.
 */
public final class CityRules {

    static final int LEAST_SPACING = 800;
    static final int MOST_SPACING = 30000;
    static final int LEAST_SIZE = 120;
    static final int MOST_SIZE = 600;
    static final int LEAST_SUNKEN_SPACING = 4000;
    static final int MOST_SUNKEN_SPACING = 60000;
    static final int LEAST_END_SPACING = 2500;

    private static final GameRuleCategory CATEGORY = GameRuleCategory.register(Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "cities"));
    private static final SavedOptions.Settings DEFAULTS = SavedOptions.defaults();

    /** Whether cities are ruined, or look as they did before their end. Only matters while a chunk is generated. */
    public static final GameRule<Boolean> RUINED_CITIES = yesOrNo(DEFAULTS.ruinedCities());
    /** Average distance between cities, in blocks. */
    static final GameRule<Integer> CITY_SPACING = number(DEFAULTS.citySpacing(), LEAST_SPACING, MOST_SPACING);
    /** Whether there are small towns along the highways of the Overworld. */
    static final GameRule<Boolean> TOWNS = yesOrNo(DEFAULTS.towns());
    /** Whether villagers live on bridges and in a few of the towns. */
    static final GameRule<Boolean> VILLAGER_OUTPOSTS = yesOrNo(DEFAULTS.villagerOutposts());
    /** Whether pillagers hold bridges and block highways. */
    static final GameRule<Boolean> PILLAGER_OUTPOSTS = yesOrNo(DEFAULTS.pillagerOutposts());
    /** Whether the game's own villages are still there too. */
    static final GameRule<Boolean> VANILLA_VILLAGES = yesOrNo(DEFAULTS.vanillaVillages());
    static final GameRule<Boolean> NETHER_CITIES = yesOrNo(DEFAULTS.netherCities());
    static final GameRule<Integer> NETHER_CITY_SPACING = number(DEFAULTS.netherCitySpacing(), LEAST_SPACING, MOST_SPACING);
    /** Radius of the largest city in the Nether, in blocks. */
    static final GameRule<Integer> NETHER_CITY_SIZE = number(DEFAULTS.netherCitySize(), LEAST_SIZE, MOST_SIZE);

    /** Whether there are cities on the bed of the deep sea. */
    static final GameRule<Boolean> SUNKEN_CITIES = yesOrNo(DEFAULTS.sunkenCities());
    static final GameRule<Integer> SUNKEN_CITY_SPACING = number(DEFAULTS.sunkenCitySpacing(), LEAST_SUNKEN_SPACING, MOST_SUNKEN_SPACING);

    /** Whether there are cities deep underground. */
    static final GameRule<Boolean> HIDDEN_CITIES = yesOrNo(DEFAULTS.hiddenCities());
    static final GameRule<Integer> HIDDEN_CITY_SPACING = number(DEFAULTS.hiddenCitySpacing(), LEAST_SUNKEN_SPACING, MOST_SUNKEN_SPACING);
    /** Whether the people of hidden cities left minutes ago instead of long ago. Only matters while a chunk is generated. */
    public static final GameRule<Boolean> JUST_LEFT = yesOrNo(DEFAULTS.hiddenCitiesJustLeft());
    /** Whether players can bring light back to a hidden city. */
    public static final GameRule<Boolean> REPAIRABLE_SUN = yesOrNo(DEFAULTS.repairableSun());

    /** Whether there are cities on the outer islands of the End. */
    static final GameRule<Boolean> END_CITIES = yesOrNo(DEFAULTS.endCities());
    static final GameRule<Integer> END_CITY_SPACING = number(DEFAULTS.endCitySpacing(), LEAST_END_SPACING, MOST_SUNKEN_SPACING);
    /** Whether players can put the cities of the End together again. */
    public static final GameRule<Boolean> MENDABLE_END_CITIES = yesOrNo(DEFAULTS.mendableEndCities());
    /** Whether the game's own end cities are still there too. */
    static final GameRule<Boolean> VANILLA_END_CITIES = yesOrNo(DEFAULTS.vanillaEndCities());

    /** Every rule under the name it is registered with. */
    public static final Map<String, GameRule<?>> ALL = Map.ofEntries(Map.entry("ruined_cities", RUINED_CITIES), Map.entry("city_spacing", CITY_SPACING), Map.entry("towns", TOWNS),
            Map.entry("villager_outposts", VILLAGER_OUTPOSTS), Map.entry("pillager_outposts", PILLAGER_OUTPOSTS), Map.entry("vanilla_villages", VANILLA_VILLAGES),
            Map.entry("nether_cities", NETHER_CITIES), Map.entry("nether_city_spacing", NETHER_CITY_SPACING), Map.entry("nether_city_size", NETHER_CITY_SIZE),
            Map.entry("sunken_cities", SUNKEN_CITIES), Map.entry("sunken_city_spacing", SUNKEN_CITY_SPACING), Map.entry("hidden_cities", HIDDEN_CITIES),
            Map.entry("hidden_city_spacing", HIDDEN_CITY_SPACING), Map.entry("hidden_cities_just_left", JUST_LEFT), Map.entry("repairable_sun", REPAIRABLE_SUN),
            Map.entry("end_cities", END_CITIES), Map.entry("end_city_spacing", END_CITY_SPACING), Map.entry("mendable_end_cities", MENDABLE_END_CITIES),
            Map.entry("vanilla_end_cities", VANILLA_END_CITIES));

    private CityRules() {
    }

    private static GameRule<Boolean> yesOrNo(boolean normally) {
        return new GameRule<>(CATEGORY, GameRuleType.BOOL, BooleanArgument.INSTANCE, GameRuleTypeVisitor::visitBoolean, Codec.BOOL,
                value -> value ? 1 : 0, normally, FeatureFlagSet.of());
    }

    private static GameRule<Integer> number(int normally, int least, int most) {
        return new GameRule<>(CATEGORY, GameRuleType.INT, new IntegerArgument(MinMaxBounds.Bounds.between(least, most)),
                GameRuleTypeVisitor::visitInteger, Codec.intRange(least, most), value -> value, normally, FeatureFlagSet.of());
    }
}
