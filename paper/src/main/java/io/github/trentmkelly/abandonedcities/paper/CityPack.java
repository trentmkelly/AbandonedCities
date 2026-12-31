package io.github.trentmkelly.abandonedcities.paper;

import io.papermc.paper.plugin.bootstrap.BootstrapContext;
import io.papermc.paper.plugin.bootstrap.PluginBootstrap;
import io.papermc.paper.plugin.lifecycle.event.types.LifecycleEvents;

import java.io.IOException;
import java.net.URISyntaxException;
import java.util.Objects;

/** The biomes have to exist before the server opens a level. */
public final class CityPack implements PluginBootstrap {
    @Override
    public void bootstrap(BootstrapContext context) {
        context.getLifecycleManager().registerEventHandler(LifecycleEvents.DATAPACK_DISCOVERY, event -> {
            try {
                var uri = Objects.requireNonNull(CityPack.class.getResource("/pack")).toURI();
                var pack = event.registrar().discoverPack(uri, "cities", options -> options.autoEnableOnServerStart(true));
                if (pack == null) {
                    throw new IllegalStateException("Failed to discover Abandoned Cities data");
                }
            } catch (IOException | URISyntaxException e) {
                throw new IllegalStateException("Cannot load Abandoned Cities data", e);
            }
        });
    }
}
