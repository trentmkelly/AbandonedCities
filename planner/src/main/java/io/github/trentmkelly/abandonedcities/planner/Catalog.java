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

/**
 * Everything a city's identity can be made of.
 *
 * @param trades         what towns live on, in place of a purpose; empty where there are no towns
 * @param townLandmarks  specialty buildings of towns
 * @param townEndings    what became of a few towns instead of what happened to the city nearby
 */
public record Catalog(Realm realm, List<Trait> purposes, List<Trait> materials, List<Trait> traditions, List<Trait> fortunes,
                      List<Trait> endings, List<Trait> quirks, List<LandmarkType> landmarks, NameParts nameParts,
                      List<Trait> trades, List<LandmarkType> townLandmarks, List<Trait> townEndings) {

    public record NameParts(List<String> starts, List<String> ends, List<String> townPatterns) {
    }

    private static final String ROOT = "/abandonedcities/planner/";
    private static final String TOWN = "town/";
    private static final Gson GSON = new GsonBuilder()
            .setFieldNamingPolicy(FieldNamingPolicy.LOWER_CASE_WITH_UNDERSCORES).create();

    /** The catalogue that ships with the mod, for ordinary cities. */
    public static Catalog builtIn() {
        return of(Realm.OVERWORLD);
    }

    public static Catalog of(Realm realm) {
        if (realm == Realm.END) {
            return new Catalog(realm, List.of(), List.of(), List.of(), List.of(), List.of(), List.of(), List.of(), new NameParts(List.of(), List.of(), List.of()),
                    List.of(), List.of(), List.of());
        }
        Type traits = new TypeToken<List<Trait>>() { }.getType();
        Type landmarks = new TypeToken<List<LandmarkType>>() { }.getType();
        String in = realm.folder;
        return new Catalog(realm, read(in + "purposes", traits), read(in + "materials", traits), read(in + "traditions", traits),
                read(in + "fortunes", traits), read(in + "endings", traits), read(in + "quirks", traits),
                read(in + "landmarks", landmarks), read(in + "names", NameParts.class),
                realm.hasTowns ? read(TOWN + "trades", traits) : List.of(), realm.hasTowns ? read(TOWN + "landmarks", landmarks) : List.of(),
                realm.hasTowns ? read(TOWN + "endings", traits) : List.of());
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
