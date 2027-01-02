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

    /**
     * Writes something in the air, for signs that are read from afar.
     *
     * @param x       the middle of the text, and {@code y} its lower edge
     * @param side    where it faces: north, east, south, west
     * @param scale   1 is a quarter of a block for each line
     * @param colour  as 0xRRGGBB
     */
    default void text(double x, double y, double z, int side, double scale, int colour, String text) {
    }

    /** Lets somebody live here, such as a {@code villager} with the job {@code farmer}, or {@code none}. */
    default void life(int x, int y, int z, String kind, String job) {
    }

    /** Places a mob spawner for this kind of creature. */
    default void spawner(int x, int y, int z, String kind) {
        set(x, y, z, "spawner");
    }

    /** Places a container filled from a loot table of this mod. */
    void container(int x, int y, int z, String block, String loot);
}
