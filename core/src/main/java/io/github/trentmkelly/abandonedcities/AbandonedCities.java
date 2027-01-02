package io.github.trentmkelly.abandonedcities;

import io.github.trentmkelly.abandonedcities.game.Game;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.mend.Mending;
import io.github.trentmkelly.abandonedcities.sun.Suns;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

public final class AbandonedCities {

    public static final String MOD_ID = "abandonedcities";
    public static final Logger LOG = LoggerFactory.getLogger("Abandoned Cities");
    private static final Set<String> MISSING = ConcurrentHashMap.newKeySet();

    private AbandonedCities() {
    }

    /** Called once by each loader's entry point. */
    public static void init() {
        LOG.info("Loaded on {}", Game.INSTANCE.name());
    }

    /** Has to be called once in every tick of each dimension. */
    public static void tick(World world) {
        Suns.tick(world);
        Mending.tick(world);
        Exam.tick(world);
    }

    /** For things that this version of the game should have, but does not. Says so once for each. */
    public static void missing(String kind, String id) {
        if (MISSING.add(kind + " " + id)) {
            LOG.warn("This version has no {} called {}", kind, id);
        }
    }
}
