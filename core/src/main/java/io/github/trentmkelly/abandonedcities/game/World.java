package io.github.trentmkelly.abandonedcities.game;

import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import io.github.trentmkelly.abandonedcities.worldgen.Rule;

import java.nio.file.Path;
import java.util.List;

/** One dimension of a running world. Except where it says so, only for the thread that runs it. */
public interface World {

    /** What is different about a block that is put somewhere. */
    enum How {
        NORMALLY,
        /** Without asking its neighbours what they think of it, for when there are thousands. Nothing drops. */
        QUIETLY
    }

    // ---- From any thread

    long seed();

    /** Null for dimensions of other mods. */
    Realm realm();

    /** Where the world is saved. */
    Path folder();

    /** The value of a game rule, with 0 and 1 for false and true. */
    int setting(Rule rule);

    /** The cities of this dimension, or null if it has none. */
    CityWorld cities();

    // ---- Time and memory

    long time();

    <T extends Memory> T recall(Memory.Kind<T> kind);

    /** The same, but null if there is nothing yet. */
    <T extends Memory> T recallIfAny(Memory.Kind<T> kind);

    // ---- Blocks

    boolean isLoaded(int chunkX, int chunkZ);

    /** Whether things move here, so that something can fall. */
    boolean isMoving(int x, int z);

    BlockKind at(int x, int y, int z);

    /** Whether something else could simply take its place, as with air, water and grass. */
    boolean isReplaceable(int x, int y, int z);

    void set(int x, int y, int z, BlockKind block, How how);

    /** Whether there is a container here with something in it. Those that nobody opened yet do not count. */
    boolean holdsThings(int x, int y, int z);

    /** Fills a container once somebody opens it. */
    void fill(int x, int y, int z, String lootTable, long seed);

    /** Lets a fence or the like find its neighbours again. */
    void join(int x, int y, int z);

    /** Lets a crop ripen at once. False if this is none. */
    boolean ripen(int x, int y, int z);

    /** Changes biomes of a loaded chunk, and lets everybody know. */
    void paint(int chunkX, int chunkZ, Painter painter);

    /** Chooses a new biome, or null to leave it as it is. */
    @FunctionalInterface
    interface Painter {

        /** @param now  the biome until now, or null if it is not one of ours */
        CityBiome at(int x, int y, int z, CityBiome now);
    }

    // ---- Whoever is there

    List<? extends Being> players();

    /** Everybody alive in these chunks, or if {@code monsters} is set, only those. The upper corner is not part of it. */
    List<? extends Being> beings(double minX, double minY, double minZ, double maxX, double maxY, double maxZ, boolean monsters);

    // ---- Things to see and hear

    void sound(Sound sound, double x, double y, double z, float volume, float pitch);

    /** Can be seen from far away. */
    void sparks(Spark spark, double x, double y, double z, int count, double spreadX, double spreadY, double spreadZ, double speed);

    /** One bright glow, as 0xRRGGBB. */
    void glow(double x, double y, double z, int colour);

    /** A bolt that only looks dangerous. */
    void lightning(double x, double y, double z);

    /** Lets a hanging block fall, and hurt whoever is below. */
    void drop(int x, int y, int z);

    /** Lets these players see another block here than there is, or if it is null, the real one again. */
    void pretend(List<? extends Being> who, int x, int y, int z, BlockKind block);

    /** Shows blocks that move, to those who watch. The world itself does not know them. */
    Phantoms phantoms(List<? extends Being> who, List<Phantoms.Path> paths, int ticks);

    /** Throws a warm crystal out of this block. */
    void popCrystal(int x, int y, int z);

    // ---- Maps

    /** Whether the game still has this map. */
    boolean hasMap(int number);

    /** Whether this map shows the dimension that we are in. */
    boolean isMapOfHere(int number);

    int newMapNumber();

    void printMap(int number, CityMap.Sheet sheet, byte[] picture);

    // ---- For the exam, see Exam

    /** Loads a chunk sooner or later and keeps it, until it is told not to. */
    void keepLoaded(int chunkX, int chunkZ, boolean loaded);

    /** Whether there is a loot table with this name, and something in it. */
    boolean hasLoot(String table);

    /** Saves everything, and ends the program. */
    void stopServer();
}
