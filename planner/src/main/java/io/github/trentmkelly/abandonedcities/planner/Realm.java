package io.github.trentmkelly.abandonedcities.planner;

/** A dimension that can have cities. Each has traits, buildings and materials of its own. */
public enum Realm {
    OVERWORLD(""), NETHER("nether/");

    /** Where its data lies, inside the folders of the planner and the builder. */
    public final String folder;

    Realm(String folder) {
        this.folder = folder;
    }
}
