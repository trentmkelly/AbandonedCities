package io.github.trentmkelly.abandonedcities;

import io.github.trentmkelly.abandonedcities.platform.Platform;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public final class AbandonedCities {

    public static final String MOD_ID = "abandonedcities";
    public static final Logger LOG = LoggerFactory.getLogger("Abandoned Cities");

    private AbandonedCities() {
    }

    /** Called once by each loader's entry point. */
    public static void init() {
        LOG.info("Loaded on {}", Platform.INSTANCE.name());
    }
}
