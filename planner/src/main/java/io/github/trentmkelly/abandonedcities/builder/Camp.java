package io.github.trentmkelly.abandonedcities.builder;

/** Something on a highway that was built after the cities fell. */
interface Camp {

    void build(Canvas canvas);

    /** True where the road has no barriers and wrecks of its own, at this distance along it. */
    boolean covers(double along);
}
