package io.github.trentmkelly.abandonedcities.vanilla;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.level.Level;

final class PrintedMapItem extends MapItem {

    private final boolean region;

    PrintedMapItem(Properties properties, boolean region) {
        super(properties);
        this.region = region;
    }

    @Override
    public void inventoryTick(ItemStack stack, ServerLevel level, Entity owner, EquipmentSlot slot) {
        super.inventoryTick(stack, level, owner, slot);
        if (owner instanceof ServerPlayer player) {
            PrintedMap.carry(stack, region, player, slot == EquipmentSlot.MAINHAND || slot == EquipmentSlot.OFFHAND);
        }
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (region) {
            return super.use(level, player, hand);
        }
        return !(player instanceof ServerPlayer reader) || PrintedMap.turn(player.getItemInHand(hand), reader) ? InteractionResult.SUCCESS : InteractionResult.FAIL;
    }
}
