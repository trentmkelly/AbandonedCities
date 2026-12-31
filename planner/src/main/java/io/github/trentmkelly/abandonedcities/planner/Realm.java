package io.github.trentmkelly.abandonedcities.planner;

/** A dimension that can have cities. Each has buildings and materials of its own, and all but the End have ordinary cities with an identity. */
public enum Realm {
    OVERWORLD("", true), NETHER("nether/", false), END("end/", false);

    /** Where its data lies, inside the folders of the planner and the builder. */
    public final String folder;
    /** Whether there are towns between its cities. */
    public final boolean hasTowns;

    Realm(String folder, boolean hasTowns) {
        this.folder = folder;
        this.hasTowns = hasTowns;
    }
}
