package io.github.trentmkelly.abandonedcities.game;

/** A block in one of its states. The same state is always equal to itself. */
public interface BlockKind {

    /** Without properties, and without the part before the colon. */
    String name();

    /** Whether both are the same block, in whatever state. */
    boolean is(BlockKind other);

    boolean isAir();

    boolean isWater();

    /** Whether it reaches out to its neighbours, like fences, panes and walls. */
    boolean joins();

    /** Whether water above it turns into a column of bubbles. */
    boolean bubbles();

    /** Whether villagers look for it, such as beds and workplaces. */
    boolean isSought();

    /** Whether there is more to it than its state, such as what is in a chest. */
    boolean holdsMore();
}
