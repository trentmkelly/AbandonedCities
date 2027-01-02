package io.github.trentmkelly.abandonedcities.game;

/** The particles of the game that the mod uses. */
public enum Spark {

    REVERSE_PORTAL("reverse_portal"), END_ROD("end_rod"), EXPLOSION("explosion_emitter"), GUST("gust_emitter_large");

    public final String id;

    Spark(String id) {
        this.id = id;
    }
}
