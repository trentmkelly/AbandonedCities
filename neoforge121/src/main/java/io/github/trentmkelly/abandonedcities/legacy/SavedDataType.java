package io.github.trentmkelly.abandonedcities.legacy;

import com.mojang.serialization.Codec;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.function.Supplier;

/** Use the shared codecs with 1.21.1's per-dimension factories. No vanilla fixer owns our format. */
public final class SavedDataType<T extends SavedData> {
    private final String name;
    private final Codec<T> codec;
    private final SavedData.Factory<T> factory;

    public SavedDataType(ResourceLocation id, Supplier<T> empty, Codec<T> codec, DataFixTypes unused) {
        this.name = id.getNamespace() + "_" + id.getPath();
        this.codec = codec;
        this.factory = new SavedData.Factory<>(empty, (tag, registry) -> codec.parse(NbtOps.INSTANCE, tag).getOrThrow());
    }

    public CompoundTag save(T value) {
        return (CompoundTag) codec.encodeStart(NbtOps.INSTANCE, value).getOrThrow();
    }

    public T get(ServerLevel level) {
        return level.getDataStorage().get(factory, name);
    }

    public T computeIfAbsent(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(factory, name);
    }
}
