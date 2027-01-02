package io.github.trentmkelly.abandonedcities;

import java.util.List;

/**
 * The music discs that can be found in cities. Each has an item, {@code music_disc_} and its name, and is described by the
 * files with its name in the resources. The music itself is made in the folder {@code music} of the repository.
 */
public final class Music {

    public static final List<String> DISCS = List.of("terminus", "fathom", "lamplight");

    public static final String ITEM = "music_disc_";

    private Music() {
    }
}
