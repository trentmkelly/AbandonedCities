package io.github.trentmkelly.abandonedcities.vanilla;

import com.mojang.serialization.Codec;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.worldgen.Config;
import io.github.trentmkelly.abandonedcities.worldgen.Rule;
import net.minecraft.advancements.predicates.MinMaxBounds;
import net.minecraft.commands.arguments.BooleanArgument;
import net.minecraft.commands.arguments.IntegerArgument;
import net.minecraft.world.flag.FeatureFlagSet;
import net.minecraft.world.level.gamerules.GameRule;
import net.minecraft.world.level.gamerules.GameRuleCategory;
import net.minecraft.world.level.gamerules.GameRuleType;
import net.minecraft.world.level.gamerules.GameRuleTypeVisitor;
import net.minecraft.world.level.gamerules.GameRules;

import java.util.EnumMap;
import java.util.Map;

/** Each {@link Rule} as a game rule. */
public final class CityRules {

    private static final GameRuleCategory CATEGORY = GameRuleCategory.register(CityItems.id("cities"));
    private static final Map<Rule, GameRule<?>> ALL = new EnumMap<>(Rule.class);

    /** See {@link Rule#RUINED_CITIES}. Without it, the game could not read the rules of older worlds. Visitors are what shows rules to players. */
    static final GameRule<Boolean> RUINED = new GameRule<>(CATEGORY, GameRuleType.BOOL, BooleanArgument.INSTANCE, (visitor, rule) -> {
    }, Codec.BOOL, value -> value ? 1 : 0, true, FeatureFlagSet.of());

    static {
        for (Rule rule : Rule.values()) {
            ALL.put(rule, rule.isNumber ? number(rule) : yesOrNo(rule));
        }
    }

    private CityRules() {
    }

    static GameRule<?> of(Rule rule) {
        return ALL.get(rule);
    }

    static int read(GameRules rules, Rule rule) {
        Object value = rules.get(ALL.get(rule));
        return value instanceof Boolean yes ? yes ? 1 : 0 : (Integer) value;
    }

    /** For worlds from before there was a {@link Rule#DAMAGE}, when they are opened for the first time. */
    @SuppressWarnings("unchecked")
    public static void renew(GameRules rules) {
        if (!rules.get(RUINED)) {
            rules.set((GameRule<Integer>) ALL.get(Rule.DAMAGE), Rule.DAMAGE.least, null);
            rules.set(RUINED, true, null);
            AbandonedCities.LOG.info("Cities of this world had no damage, and keep it that way");
        }
    }

    private static GameRule<Boolean> yesOrNo(Rule rule) {
        return new GameRule<>(CATEGORY, GameRuleType.BOOL, BooleanArgument.INSTANCE, GameRuleTypeVisitor::visitBoolean, Codec.BOOL,
                value -> value ? 1 : 0, Config.of(rule) != 0, FeatureFlagSet.of());
    }

    private static GameRule<Integer> number(Rule rule) {
        return new GameRule<>(CATEGORY, GameRuleType.INT, new IntegerArgument(MinMaxBounds.Bounds.between(rule.least, rule.most)),
                GameRuleTypeVisitor::visitInteger, Codec.intRange(rule.least, rule.most), value -> value, Config.of(rule), FeatureFlagSet.of());
    }
}
