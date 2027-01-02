package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.worldgen.Config;
import io.github.trentmkelly.abandonedcities.worldgen.Rule;
import net.minecraft.world.level.GameRules;

import java.util.EnumMap;
import java.util.Map;
import java.util.function.ToIntFunction;

/** Each {@link Rule} as a game rule. There are no categories of mods in this version. */
public final class CityRules {

    private static final Map<Rule, ToIntFunction<GameRules>> ALL = new EnumMap<>(Rule.class);

    /** See {@link Rule#RUINED_CITIES}. */
    public static final String RUINED = AbandonedCities.MOD_ID + ":" + Rule.RUINED_CITIES;
    private static GameRules.Key<GameRules.BooleanValue> ruined;
    private static GameRules.Key<GameRules.IntegerValue> damage;

    private CityRules() {
    }

    static void register() {
        for (Rule rule : Rule.values()) {
            String name = AbandonedCities.MOD_ID + ":" + rule.id;
            if (rule.isNumber) {
                GameRules.Key<GameRules.IntegerValue> key = GameRules.register(name, GameRules.Category.MISC, GameRules.IntegerValue.create(Config.of(rule)));
                ALL.put(rule, rules -> rule.within(rules.getInt(key)));
                damage = rule == Rule.DAMAGE ? key : damage;
            } else {
                GameRules.Key<GameRules.BooleanValue> key = GameRules.register(name, GameRules.Category.MISC, GameRules.BooleanValue.create(Config.of(rule) != 0));
                ALL.put(rule, rules -> rules.getBoolean(key) ? 1 : 0);
            }
        }
        ruined = GameRules.register(RUINED, GameRules.Category.MISC, GameRules.BooleanValue.create(true));
    }

    /** For worlds from before there was a {@link Rule#DAMAGE}, when they are opened for the first time. */
    public static void renew(GameRules rules) {
        if (!rules.getBoolean(ruined)) {
            rules.getRule(damage).set(Rule.DAMAGE.least, null);
            rules.getRule(ruined).set(true, null);
            AbandonedCities.LOG.info("Cities of this world had no damage, and keep it that way");
        }
    }

    static int read(GameRules rules, Rule rule) {
        return ALL.get(rule).applyAsInt(rules);
    }
}
