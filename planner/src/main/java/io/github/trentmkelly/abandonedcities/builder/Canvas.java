package io.github.trentmkelly.abandonedcities.builder;

/**
 * One chunk to build in. Blocks are named as in commands, without the {@code minecraft:}, for example
 * {@code oak_stairs[facing=north]}. Positions outside the chunk are ignored.
 */
public interface Canvas {

    int minX();

    int minZ();

    /** The first free height above solid ground, including the sea bed, before anything was built. */
    int surface(int x, int z);

    /** The block that forms the natural ground here, such as grass or sand. */
    String topBlock(int x, int z);

    boolean isSolid(int x, int y, int z);

    void set(int x, int y, int z, String block);

    /** The same for hand-drawn buildings, which already name the exact blocks they want. */
    default void place(int x, int y, int z, String block) {
        set(x, y, z, block);
    }

    /** False where there is only rock, so that no street or garden can be here. */
    default boolean isOpen(int x, int z) {
        return true;
    }

    /** Places a container filled from a loot table of this mod. */
    void container(int x, int y, int z, String block, String loot);
}
