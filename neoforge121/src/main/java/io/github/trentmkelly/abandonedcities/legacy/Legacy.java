package io.github.trentmkelly.abandonedcities.legacy;

import com.google.gson.JsonObject;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.chunk.LevelChunk;

/** Translates block-space edits, inventory slots and entity tags for 1.21.1. */
public final class Legacy {
    private Legacy() {}

    public interface Edit {
        Holder<Biome> at(int x, int y, int z);
    }

    public static void fill(ServerLevel level, LevelChunk chunk, Edit edit) {
        chunk.fillBiomesFromNoise((x, y, z, sampler) ->
                edit.at(QuartPos.toBlock(x), QuartPos.toBlock(y), QuartPos.toBlock(z)),
                level.getChunkSource().randomState().sampler());
    }

    public static Holder<Biome> biome(LevelChunk chunk, int x, int y, int z) {
        return chunk.getNoiseBiome(QuartPos.fromBlock(x), QuartPos.fromBlock(y), QuartPos.fromBlock(z));
    }

    public static EquipmentSlot hand(Entity owner, ItemStack stack, boolean selected) {
        if (selected) return EquipmentSlot.MAINHAND;
        return owner instanceof Player player && player.getOffhandItem() == stack ? EquipmentSlot.OFFHAND : null;
    }

    public static void text(CompoundTag display, CompoundTag content) {
        var json = new JsonObject();
        json.addProperty("text", content.getString("text"));
        json.addProperty("color", content.getString("color"));
        json.addProperty("bold", content.getBoolean("bold"));
        display.putString("text", json.toString());
    }

    public static void equip(CompoundTag mob, CompoundTag item) {
        var hands = new ListTag();
        hands.add(item);
        hands.add(new CompoundTag());
        mob.put("HandItems", hands);
    }

    public static void resident(CompoundTag mob, String name) {
        mob.putString("id", "minecraft:" + (name.equals("copper_golem") ? "allay" : name));
    }
}
