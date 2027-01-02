package io.github.trentmkelly.abandonedcities.game;

import io.github.trentmkelly.abandonedcities.planner.CityMap;

import java.nio.file.Path;
import java.util.Map;
import java.util.ServiceLoader;
import java.util.concurrent.Executor;

/**
 * One version of the game together with its loader. Everything in this package is what such a version has to provide;
 * everything else in this module works the same on all of them. Registered in META-INF/services.
 */
public interface Game {

    Game INSTANCE = ServiceLoader.load(Game.class, Game.class.getClassLoader())
            .findFirst()
            .orElseThrow(() -> new IllegalStateException("No implementation of Game found"));

    /** For the log, such as {@code Fabric 26.4.1}. */
    String name();

    Path configFolder();

    /** Where slow work is done, away from the thread that runs the world. */
    Executor background();

    /**
     * A block with these properties, and the normal value for all others. Ask {@link io.github.trentmkelly.abandonedcities.worldgen.Blocks} instead,
     * which knows what to do about blocks that this version does not have.
     *
     * @param id       such as {@code minecraft:oak_stairs}
     * @param lenient  whether to ignore properties and values that the block does not have
     * @return null if there is no such block, or if it lacks one of the properties
     */
    BlockKind block(String id, Map<String, String> properties, boolean lenient);

    /** Whether there is a creature of this kind, such as {@code iron_golem}. */
    boolean hasMob(String kind);

    /** What each of the numbers in the picture of a map looks like, as 0xRRGGBB, or -1 for those that show nothing. */
    int[] mapColours();

    /** Draws the symbols of places onto a map, where they cannot be laid over it. Runs in the background. */
    default void drawSymbols(byte[] picture, CityMap map, CityMap.Sheet sheet) {
    }
}
