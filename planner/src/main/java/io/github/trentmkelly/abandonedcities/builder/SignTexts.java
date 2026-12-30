package io.github.trentmkelly.abandonedcities.builder;

import com.google.gson.Gson;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import java.util.Objects;

/**
 * What is written beside the roads.
 *
 * @param adverts   for each kind of specialty building, what its owners put on billboards
 * @param any       adverts for any city
 * @param graffiti  what travellers left on them afterwards
 * @param welcome   signs where a city or town begins
 * @param farewell  what was painted over those, by how the place ended
 */
record SignTexts(Map<String, List<String>> adverts, List<String> any, List<String> graffiti, List<String> welcome, Map<String, String> farewell) {

    static final SignTexts ALL = read();

    private static SignTexts read() {
        String path = "/abandonedcities/builder/signs.json";
        try (Reader reader = new InputStreamReader(Objects.requireNonNull(SignTexts.class.getResourceAsStream(path), path), StandardCharsets.UTF_8)) {
            return new Gson().fromJson(reader, SignTexts.class);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
