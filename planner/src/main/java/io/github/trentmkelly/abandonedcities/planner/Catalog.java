package io.github.trentmkelly.abandonedcities.planner;

import com.google.gson.FieldNamingPolicy;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.reflect.TypeToken;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.lang.reflect.Type;
import java.nio.charset.StandardCharsets;
import java.util.List;

/** Everything a city's identity can be made of. */
public record Catalog(List<Trait> purposes, List<Trait> materials, List<Trait> traditions, List<Trait> fortunes,
                      List<Trait> endings, List<Trait> quirks, List<LandmarkType> landmarks, NameParts nameParts) {

    public record NameParts(List<String> starts, List<String> ends, List<String> townPatterns) {
    }

    private static final String ROOT = "/abandonedcities/planner/";
    private static final Gson GSON = new GsonBuilder()
            .setFieldNamingPolicy(FieldNamingPolicy.LOWER_CASE_WITH_UNDERSCORES).create();

    /** The catalogue that ships with the mod. */
    public static Catalog builtIn() {
        Type traits = new TypeToken<List<Trait>>() { }.getType();
        Type landmarks = new TypeToken<List<LandmarkType>>() { }.getType();
        return new Catalog(read("purposes", traits), read("materials", traits), read("traditions", traits),
                read("fortunes", traits), read("endings", traits), read("quirks", traits),
                read("landmarks", landmarks), read("names", NameParts.class));
    }

    private static <T> T read(String name, Type type) {
        try (InputStream in = Catalog.class.getResourceAsStream(ROOT + name + ".json")) {
            if (in == null) {
                throw new IllegalStateException("Missing planner data: " + name);
            }
            try (Reader reader = new InputStreamReader(in, StandardCharsets.UTF_8)) {
                return GSON.fromJson(reader, type);
            }
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
