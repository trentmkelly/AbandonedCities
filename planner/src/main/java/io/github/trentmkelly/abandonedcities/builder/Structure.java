package io.github.trentmkelly.abandonedcities.builder;

/** Something with walls and a front door, as the ground around it sees it. */
interface Structure {

    /** The first empty layer inside, level with the pavement in front. */
    int floor();

    /** The first layer above everything that belongs to it. */
    int top();

    /** True if there is a solid outer wall here. */
    boolean isWall(int x, int y, int z);

    /** True if it came down altogether. */
    boolean isHeap();

    /** True on the way from the street to the front door, outside the walls. */
    boolean isPath(int x, int z);

    /** True if a good part of it has collapsed. */
    boolean isRuined();
}
