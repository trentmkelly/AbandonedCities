package io.github.trentmkelly.abandonedcities.vanilla;

import com.google.gson.JsonObject;
import com.mojang.serialization.Dynamic;
import com.mojang.serialization.JsonOps;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.game.Memory;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.saveddata.SavedData;

/** Keeps a {@link Memory} in the files of a dimension. */
final class SavedMemory extends SavedData {

    final Memory memory;

    private SavedMemory(Memory memory) {
        this.memory = memory;
        memory.onChange(this::setDirty);
    }

    private static SavedData.Factory<SavedMemory> factory(Memory.Kind<?> kind) {
        return new SavedData.Factory<>(() -> new SavedMemory(kind.blank().get()),
                (tag, registries) -> new SavedMemory(kind.load().apply(new Dynamic<>(NbtOps.INSTANCE, tag).convert(JsonOps.INSTANCE).getValue().getAsJsonObject())));
    }

    private static String file(Memory.Kind<?> kind) {
        return AbandonedCities.MOD_ID + "_" + kind.name();
    }

    static SavedMemory of(ServerLevel level, Memory.Kind<?> kind) {
        return level.getDataStorage().computeIfAbsent(factory(kind), file(kind));
    }

    /** Null if there is none yet. */
    static SavedMemory ifAny(ServerLevel level, Memory.Kind<?> kind) {
        return level.getDataStorage().get(factory(kind), file(kind));
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        JsonObject saved = memory.save();
        return tag.merge((CompoundTag) new Dynamic<>(JsonOps.INSTANCE, saved).convert(NbtOps.INSTANCE).getValue());
    }
}
