package io.github.trentmkelly.abandonedcities.worldgen;

import com.mojang.serialization.Codec;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import net.minecraft.commands.arguments.BooleanArgument;
import net.minecraft.resources.Identifier;
import net.minecraft.world.flag.FeatureFlagSet;
import net.minecraft.world.level.gamerules.GameRule;
import net.minecraft.world.level.gamerules.GameRuleCategory;
import net.minecraft.world.level.gamerules.GameRuleType;
import net.minecraft.world.level.gamerules.GameRuleTypeVisitor;

/** Game rules, which players can set for each world when they create it, or later with a command. */
public final class CityRules {

    private static final GameRuleCategory CATEGORY = GameRuleCategory.register(Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "cities"));

    /** Whether cities are ruined, or look as they did before their end. Only matters while a chunk is generated. */
    public static final GameRule<Boolean> RUINED_CITIES = new GameRule<>(CATEGORY, GameRuleType.BOOL, BooleanArgument.INSTANCE,
            GameRuleTypeVisitor::visitBoolean, Codec.BOOL, value -> value ? 1 : 0, true, FeatureFlagSet.of());

    private CityRules() {
    }
}
