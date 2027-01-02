package io.github.trentmkelly.abandonedcities.game;

/** Blocks that only some players see. */
public interface Phantoms {

    /** From where a block comes, and to where it goes. */
    record Path(double fromX, double fromY, double fromZ, double x, double y, double z, BlockKind block) {
    }

    /** Sets out. Players have to know a thing for a moment before they can be told that it moves. */
    void go();

    void vanish();
}
