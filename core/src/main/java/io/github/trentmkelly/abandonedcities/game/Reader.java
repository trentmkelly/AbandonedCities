package io.github.trentmkelly.abandonedcities.game;

/** A player with a map. */
public interface Reader extends Being {

    /** Goes up by one each tick, from somewhere else for each player. */
    int clock();

    /** How far down they look, in degrees. */
    float pitch();

    boolean isOffHandFree();

    /** Shows them something above their hotbar. */
    void tell(Text text);
}
