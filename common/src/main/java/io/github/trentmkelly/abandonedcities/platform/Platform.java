package io.github.trentmkelly.abandonedcities.platform;

import java.nio.file.Path;
import java.util.ServiceLoader;

/** The few things that differ between loaders. Each loader registers its implementation in META-INF/services. */
public interface Platform {

    Platform INSTANCE = ServiceLoader.load(Platform.class, Platform.class.getClassLoader())
            .findFirst()
            .orElseThrow(() -> new IllegalStateException("No Platform implementation found"));

    String name();

    boolean isModLoaded(String modId);

    Path configFolder();
}
