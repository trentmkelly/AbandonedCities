package io.github.trentmkelly.abandonedcities.sun;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.google.gson.annotations.SerializedName;
import io.github.trentmkelly.abandonedcities.game.Memory;

import java.util.ArrayList;
import java.util.List;

/** What players changed about the suns of a world, and which chunks do not show it yet. */
final class SunState extends Memory {

    /** A chunk of a district that is to be lit again, at any time after now. */
    record Wait(@SerializedName("city_x") int cityX, @SerializedName("city_z") int cityZ, int district, @SerializedName("x") int chunkX, @SerializedName("z") int chunkZ) {
    }

    /** A sun that somebody gave one crystal too many. */
    record Surge(@SerializedName("city_x") int cityX, @SerializedName("city_z") int cityZ, @SerializedName("ticks_left") int ticksLeft) {
    }

    /** As it is saved. Either may be missing. */
    private record Saved(List<Wait> waiting, List<Surge> surges) {
    }

    private static final Gson GSON = new Gson();
    static final Kind<SunState> KIND = new Kind<>("suns", () -> new SunState(new Saved(null, null)), json -> new SunState(GSON.fromJson(json, Saved.class)));

    /** In the order in which the light reaches them. */
    final List<Wait> waiting;
    final List<Surge> surges;

    private SunState(Saved saved) {
        this.waiting = new ArrayList<>(saved.waiting == null ? List.of() : saved.waiting);
        this.surges = new ArrayList<>(saved.surges == null ? List.of() : saved.surges);
    }

    @Override
    public JsonObject save() {
        return GSON.toJsonTree(new Saved(waiting, surges)).getAsJsonObject();
    }
}
