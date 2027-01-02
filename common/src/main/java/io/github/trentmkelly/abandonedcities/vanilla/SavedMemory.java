package io.github.trentmkelly.abandonedcities.vanilla;

import com.google.gson.JsonObject;
import com.mojang.serialization.Codec;
import com.mojang.serialization.Dynamic;
import com.mojang.serialization.JsonOps;
import io.github.trentmkelly.abandonedcities.game.Memory;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** Keeps a {@link Memory} in the files of a dimension. */
final class SavedMemory extends SavedData {

    private static final Codec<JsonObject> JSON = Codec.PASSTHROUGH.xmap(data -> data.convert(JsonOps.INSTANCE).getValue().getAsJsonObject(),
            json -> new Dynamic<>(JsonOps.INSTANCE, json));
    private static final Map<Memory.Kind<?>, SavedDataType<SavedMemory>> TYPES = new ConcurrentHashMap<>();

    final Memory memory;

    private SavedMemory(Memory memory) {
        this.memory = memory;
        memory.onChange(this::setDirty);
    }

    static SavedDataType<SavedMemory> type(Memory.Kind<?> kind) {
        return TYPES.computeIfAbsent(kind, key -> new SavedDataType<>(CityItems.id(kind.name()), () -> new SavedMemory(kind.blank().get()),
                JSON.xmap(json -> new SavedMemory(kind.load().apply(json)), saved -> saved.memory.save()), DataFixTypes.LEVEL));
    }
}
