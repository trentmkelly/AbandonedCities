package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.builder.Mood;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;

import java.util.Locale;

/**
 * Everything that can be configured. Each is a game rule, because players can set those on the screen that creates a world, and what new
 * worlds start with is in the config file under the same name. Where cities are is settled the first time a world is opened; only those
 * that say so can still be changed later.
 */
public enum Rule {

    /** Average distance between cities, in blocks. */
    CITY_SPACING(WorldOptions.DEFAULT.citySpacing(), 800, 30000),
    /** Whether there are small towns along the highways of the Overworld. */
    TOWNS(true),
    /** Whether villagers live on bridges and in a few of the towns. */
    VILLAGER_OUTPOSTS(true),
    /** Whether pillagers hold bridges and block highways. */
    PILLAGER_OUTPOSTS(true),
    /** Whether the game's own villages are still there too. Can be changed later. */
    VANILLA_VILLAGES(true),
    NETHER_CITIES(true),
    NETHER_CITY_SPACING(2400, 800, 30000),
    /** Radius of the largest city in the Nether, in blocks. */
    NETHER_CITY_SIZE(420, 120, 600),
    /** Whether enormous things that cities once depended on stand far away from them. */
    MEGASTRUCTURES(true),
    MEGASTRUCTURE_SPACING(WorldOptions.SITE_SPACING, WorldOptions.LEAST_SITE_SPACING, 30000),
    /** Whether there are cities on the bed of the deep sea. */
    SUNKEN_CITIES(true),
    SUNKEN_CITY_SPACING(WorldOptions.SUNKEN_SPACING, 4000, 60000),
    /** Whether there are cities deep underground. */
    HIDDEN_CITIES(true),
    HIDDEN_CITY_SPACING(WorldOptions.HIDDEN_SPACING, 4000, 60000),
    /** Whether the people of hidden cities left minutes ago instead of long ago. Can be changed later, and only matters while a chunk is generated. */
    HIDDEN_CITIES_JUST_LEFT(true),
    /** Whether players can bring light back to a hidden city. Can be changed later. */
    REPAIRABLE_SUN(true),
    /** Whether there are cities on the outer islands of the End. */
    END_CITIES(true),
    END_CITY_SPACING(WorldOptions.END_SPACING, 2500, 60000),
    /** Whether players can put the cities of the End together again. Can be changed later. */
    MENDABLE_END_CITIES(true),
    /** Whether the game's own end cities are still there too. Can be changed later. */
    VANILLA_END_CITIES(true),
    /** How much of a city is broken, as in {@link Mood}. Can be changed later, and only matters while a chunk is generated. */
    DAMAGE(Mood.RUINED, Mood.WHOLE, Mood.RUBBLE),
    /** How many mob spawners a building of ordinary size has. Can be changed later, and only matters while a chunk is generated. */
    SPAWNERS(0, 0, 10);

    /**
     * What there was before {@link #DAMAGE}: yes or no. Files and worlds that say no want none at all. The game has to know it for as long
     * as there are worlds with it, but nobody gets to see it any more.
     */
    public static final String RUINED_CITIES = "ruined_cities";

    /** What both the game rule and the entry in the config file are called. */
    public final String id = name().toLowerCase(Locale.ROOT);
    /** Whether it is a number, or else yes or no. */
    public final boolean isNumber;
    public final int least;
    public final int most;
    private final int usually;

    Rule(boolean usually) {
        this.isNumber = false;
        this.least = 0;
        this.most = 1;
        this.usually = usually ? 1 : 0;
    }

    Rule(int usually, int least, int most) {
        this.isNumber = true;
        this.least = least;
        this.most = most;
        this.usually = usually;
    }

    /** What it is if nobody ever changed it, not even in the config file. */
    int usually() {
        return usually;
    }

    public int within(int value) {
        return Math.max(least, Math.min(most, value));
    }
}
