package io.github.trentmkelly.abandonedcities.map;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.Objects;

/** Vanilla clients have no language files for this mod. Keep the translation key for modded clients. */
final class MapText {
    private static final JsonObject ENGLISH = load();

    private static JsonObject load() {
        var input = MapText.class.getResourceAsStream("/assets/abandonedcities/lang/en_us.json");
        try (var reader = new InputStreamReader(Objects.requireNonNull(input), StandardCharsets.UTF_8)) {
            return new Gson().fromJson(reader, JsonObject.class);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    static MutableComponent text(String key, Object... arguments) {
        return Component.translatableWithFallback(key, ENGLISH.get(key).getAsString(), arguments);
    }
}
