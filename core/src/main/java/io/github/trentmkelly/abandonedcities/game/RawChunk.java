package io.github.trentmkelly.abandonedcities.game;

/**
 * A chunk that has terrain, but no light, plants or inhabitants yet. Nothing may look beyond its edges. All positions are
 * those of the world, and have to be inside the chunk.
 */
public interface RawChunk {

    int chunkX();

    int chunkZ();

    int minY();

    /** The highest layer there is. */
    int maxY();

    /** The first free height above solid ground, including the sea bed, when asked for the first time. */
    int surface(int x, int z);

    BlockKind at(int x, int y, int z);

    /** Whether somebody could stand on it. Water does not count. */
    boolean isSolid(int x, int y, int z);

    void set(int x, int y, int z, BlockKind block);

    /** Lets a block look around once the chunk is finished, such as a fence that has to find its neighbours. */
    void wakeLater(int x, int y, int z);

    /** Whatever a block holds besides its state is made once the chunk is loaded. */
    void expectMore(int x, int y, int z);

    void forgetMore(int x, int y, int z);

    /** Tells villagers about a bed or a workplace. They only notice those by themselves when a world is loaded again. */
    void announce(int x, int y, int z, BlockKind block);

    /** Fills a container that is already there, as soon as somebody opens it. */
    void fill(int x, int y, int z, String lootTable, long seed);

    /** Tells a mob spawner that is already there which creatures to send. */
    void spawner(int x, int y, int z, String kind);

    /** An empty socket was built here. Only matters where sockets look like some other block. */
    default void socket(int x, int y, int z) {
    }

    void add(Resident resident);

    void add(Lettering lettering);
}
