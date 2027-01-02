package io.github.trentmkelly.abandonedcities.game;

import com.google.gson.JsonObject;

import java.util.function.Function;
import java.util.function.Supplier;

/** Something that is saved with a dimension. */
public abstract class Memory {

    /**
     * What there is to remember.
     *
     * @param name  of its file
     */
    public record Kind<T extends Memory>(String name, Supplier<T> blank, Function<JsonObject, T> load) {
    }

    private Runnable onChange = () -> {
    };

    /** All of it. Worlds of older versions hold the same, so names must never change. */
    public abstract JsonObject save();

    /** Has to be called after each change, or it is lost. */
    public final void changed() {
        onChange.run();
    }

    /** For whoever keeps the files. */
    public final void onChange(Runnable action) {
        onChange = action;
    }
}
