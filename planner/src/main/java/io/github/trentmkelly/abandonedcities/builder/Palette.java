package io.github.trentmkelly.abandonedcities.builder;

import com.google.gson.FieldNamingPolicy;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.reflect.TypeToken;
import io.github.trentmkelly.abandonedcities.planner.Realm;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.lang.reflect.Type;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import java.util.Objects;

/**
 * The blocks one city was built from.
 *
 * @param walls   pairs of a main and a trim block for ordinary buildings
 * @param towers  the same for tall ones
 * @param wood    wood type of doors, fences and furniture
 * @param carved  a stone that also comes as stairs, slabs and walls, for the details of grand buildings
 * @param road    what covers the streets, unless that is asphalt
 * @param grass    what covers open ground, unless that is grass
 * @param imports  pairs of wall blocks that came from elsewhere, for a few buildings
 */
record Palette(List<List<String>> walls, List<List<String>> towers, String foundation, String roof, String roofStairs,
               String roofSlab, String flatRoof, String floor, String wood, List<String> paving, String pavingSlab,
               String cobbles, String cobblesSlab, String carved, String carvedStairs, String carvedSlab, String carvedWall,
               String road, String grass, List<List<String>> imports) {

    private static final Gson GSON = new GsonBuilder()
            .setFieldNamingPolicy(FieldNamingPolicy.LOWER_CASE_WITH_UNDERSCORES).create();

    Palette {
        road = road == null ? "gray_concrete" : road;
        grass = grass == null ? "grass_block" : grass;
        imports = imports == null ? Building.IMPORTED : imports;
    }

    /** By the id of the city's material. */
    static Map<String, Palette> all(Realm realm) {
        return in(realm.folder);
    }

    /** Everything in this folder, which ends with a slash. */
    static Map<String, Palette> in(String folder) {
        return read(folder + "palettes", new TypeToken<Map<String, Palette>>() { }.getType());
    }

    /** What each block looks like after years of neglect. */
    static Map<String, List<String>> worn(Realm realm) {
        return wornIn(realm.folder);
    }

    static Map<String, List<String>> wornIn(String folder) {
        return read(folder + "worn", new TypeToken<Map<String, List<String>>>() { }.getType());
    }

    private static <T> T read(String name, Type type) {
        String path = "/abandonedcities/builder/" + name + ".json";
        try (Reader reader = new InputStreamReader(
                Objects.requireNonNull(Palette.class.getResourceAsStream(path), path), StandardCharsets.UTF_8)) {
            return GSON.fromJson(reader, type);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
