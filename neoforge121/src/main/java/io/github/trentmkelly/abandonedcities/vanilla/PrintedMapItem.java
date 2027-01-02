package io.github.trentmkelly.abandonedcities.vanilla;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;

import java.util.List;

final class PrintedMapItem extends MapItem {

    private final boolean region;

    PrintedMapItem(Properties properties, boolean region) {
        super(properties);
        this.region = region;
    }

    @Override
    public void inventoryTick(ItemStack stack, Level level, Entity owner, int slot, boolean selected) {
        super.inventoryTick(stack, level, owner, slot, selected);
        if (owner instanceof ServerPlayer player) {
            PrintedMap.carry(stack, region, player, selected || player.getOffhandItem() == stack);
        }
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        if (region) {
            return super.use(level, player, hand);
        }
        ItemStack stack = player.getItemInHand(hand);
        return !(player instanceof ServerPlayer reader) || PrintedMap.turn(stack, reader) ? InteractionResultHolder.success(stack) : InteractionResultHolder.fail(stack);
    }

    /** The number of a city map changes whenever it is turned over, and means nothing to players. */
    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
    }
}
