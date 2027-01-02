package io.github.trentmkelly.abandonedcities.map;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import io.github.trentmkelly.abandonedcities.game.Text;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Objects;

/** What maps say. The English words always go along, because players without the mod have no language files for it. */
final class MapText {

    private static final JsonObject ENGLISH = load();

    private MapText() {
    }

    private static JsonObject load() {
        try (InputStreamReader reader = new InputStreamReader(Objects.requireNonNull(MapText.class.getResourceAsStream("/assets/abandonedcities/lang/en_us.json")), StandardCharsets.UTF_8)) {
            return new Gson().fromJson(reader, JsonObject.class);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    /** @param arguments  words, numbers or more {@link Text} */
    static Text text(String key, Object... arguments) {
        return new Text(key, ENGLISH.get(key).getAsString(), List.of(arguments), -1, true, List.of());
    }
}
