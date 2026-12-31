package io.github.trentmkelly.abandonedcities.legacy;

import com.google.gson.JsonObject;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.entity.monster.AbstractIllager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.chunk.LevelChunk;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/** Translates block-space edits, inventory slots and entity tags for 1.21.1. */
@EventBusSubscriber(modid = AbandonedCities.MOD_ID)
public final class Legacy {
    private static final String POST = AbandonedCities.MOD_ID + ":post";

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

    // 1.21.1 has Mob.restrictTo, but does not save its centre or radius.
    public static void guard(CompoundTag mob, BlockPos pos, int radius) {
        var data = new CompoundTag();
        data.putIntArray(POST, new int[]{pos.getX(), pos.getY(), pos.getZ(), radius});
        mob.put("NeoForgeData", data);
    }

    @SubscribeEvent
    public static void returnToPost(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide() || !(event.getEntity() instanceof Mob mob)) return;
        if (!(mob instanceof AbstractIllager || mob instanceof IronGolem)) return;
        int[] post = mob.getPersistentData().getIntArray(POST);
        if (post.length == 4) mob.restrictTo(new BlockPos(post[0], post[1], post[2]), post[3]);
    }

    public static void resident(CompoundTag mob, String name) {
        mob.putString("id", "minecraft:" + (name.equals("copper_golem") ? "allay" : name));
    }
}
