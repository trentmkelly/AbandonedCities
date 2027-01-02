package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.worldgen.Config;
import io.github.trentmkelly.abandonedcities.worldgen.Rule;
import net.minecraft.world.level.GameRules;

import java.util.EnumMap;
import java.util.Map;
import java.util.function.ToIntFunction;

/** Each {@link Rule} as a game rule. There are no categories of mods in this version. */
final class CityRules {

    private static final Map<Rule, ToIntFunction<GameRules>> ALL = new EnumMap<>(Rule.class);

    private CityRules() {
    }

    static void register() {
        for (Rule rule : Rule.values()) {
            String name = AbandonedCities.MOD_ID + ":" + rule.id;
            if (rule.isNumber) {
                GameRules.Key<GameRules.IntegerValue> key = GameRules.register(name, GameRules.Category.MISC, GameRules.IntegerValue.create(Config.of(rule)));
                ALL.put(rule, rules -> rule.within(rules.getInt(key)));
            } else {
                GameRules.Key<GameRules.BooleanValue> key = GameRules.register(name, GameRules.Category.MISC, GameRules.BooleanValue.create(Config.of(rule) != 0));
                ALL.put(rule, rules -> rules.getBoolean(key) ? 1 : 0);
            }
        }
    }

    static int read(GameRules rules, Rule rule) {
        return ALL.get(rule).applyAsInt(rules);
    }
}
