package io.github.trentmkelly.abandonedcities.mend;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import io.github.trentmkelly.abandonedcities.game.Memory;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

/** Which cities of the End players have begun to mend, and which chunks do not show it yet. */
final class MendState extends Memory {

    /** A chunk that still looks as if some of the mended parts were broken: one bit for each. */
    record Wait(int x, int z, int missing) {
    }

    /** One city. */
    static final class Mended {

        final int x;
        final int z;
        /** One bit for each part that somebody mended. */
        int parts;
        /** From the middle outwards. */
        final List<Wait> waiting;

        Mended(int x, int z, int parts, List<Wait> waiting) {
            this.x = x;
            this.z = z;
            this.parts = parts;
            this.waiting = new ArrayList<>(waiting);
        }
    }

    /** As it is saved. Lists may be missing. */
    private record SavedCity(int x, int z, int parts, List<Wait> waiting) {
    }

    private record Saved(List<SavedCity> cities) {
    }

    private static final Gson GSON = new Gson();
    static final Kind<MendState> KIND = new Kind<>("mended", () -> new MendState(new Saved(null)), json -> new MendState(GSON.fromJson(json, Saved.class)));

    final List<Mended> cities = new ArrayList<>();
    /** What is going on in each city right now. Not saved: whatever is not finished begins again. */
    private final Map<Mended, Works> works = new IdentityHashMap<>();

    private MendState(Saved saved) {
        if (saved.cities != null) {
            saved.cities.forEach(city -> cities.add(new Mended(city.x, city.z, city.parts, city.waiting == null ? List.of() : city.waiting)));
        }
    }

    @Override
    public JsonObject save() {
        return GSON.toJsonTree(new Saved(cities.stream().map(city -> new SavedCity(city.x, city.z, city.parts, city.waiting)).toList())).getAsJsonObject();
    }

    Works works(Mended city) {
        return works.computeIfAbsent(city, key -> new Works());
    }
}
