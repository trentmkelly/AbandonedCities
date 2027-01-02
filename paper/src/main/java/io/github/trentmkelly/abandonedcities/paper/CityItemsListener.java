package io.github.trentmkelly.abandonedcities.paper;

import io.github.trentmkelly.abandonedcities.map.MapLoot;
import io.github.trentmkelly.abandonedcities.sun.Sockets;
import io.github.trentmkelly.abandonedcities.vanilla.ServerWorld;
import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.Items;
import org.bukkit.GameMode;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.block.Block;
import org.bukkit.craftbukkit.entity.CraftPlayer;
import org.bukkit.craftbukkit.inventory.CraftItemStack;
import org.bukkit.event.Event;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.BlockBreakEvent;
import org.bukkit.event.block.BlockExplodeEvent;
import org.bukkit.event.block.BlockPistonExtendEvent;
import org.bukkit.event.block.BlockPistonRetractEvent;
import org.bukkit.event.entity.EntityExplodeEvent;
import org.bukkit.event.player.PlayerInteractEvent;
import org.bukkit.event.world.LootGenerateEvent;
import org.bukkit.inventory.EquipmentSlot;

import java.util.concurrent.ThreadLocalRandom;

final class CityItemsListener implements Listener {
    static NamespacedKey socketKey(BlockPos pos) {
        return new NamespacedKey("abandonedcities", "socket/" + pos.asLong());
    }

    /** Only protect blocks placed as sockets by the builder. Other froglights and deepslate are ordinary blocks. */
    private static boolean socket(Block block) {
        if (block.getType() != Material.REINFORCED_DEEPSLATE && block.getType() != Material.PEARLESCENT_FROGLIGHT) {
            return false;
        }
        var key = socketKey(new BlockPos(block.getX(), block.getY(), block.getZ()));
        return block.getChunk().getPersistentDataContainer().has(key);
    }

    @EventHandler(priority = EventPriority.HIGH)
    public void use(PlayerInteractEvent event) {
        if (!event.getAction().isRightClick() || event.getHand() == null || event.useItemInHand() == Event.Result.DENY
                || event.getPlayer().getGameMode() == GameMode.SPECTATOR
                || !(event.getPlayer().getWorld().getGenerator() instanceof CityGenerator)) {
            return;
        }
        var player = ((CraftPlayer) event.getPlayer()).getHandle();
        var hand = event.getHand() == EquipmentSlot.HAND ? InteractionHand.MAIN_HAND : InteractionHand.OFF_HAND;
        var block = event.getClickedBlock();
        if (block != null && event.useInteractedBlock() == Event.Result.DENY) {
            return;
        }
        var stack = player.getItemInHand(hand);
        if (block != null && block.getType() == Material.REINFORCED_DEEPSLATE && stack.is(Items.AMETHYST_SHARD)
                && PaperMaps.kind(stack).equals("warm_crystal") && socket(block)) {
            var pos = new BlockPos(block.getX(), block.getY(), block.getZ());
            event.setCancelled(true);
            if (Sockets.insert(ServerWorld.of(player.level()), pos.getX(), pos.getY(), pos.getZ())) {
                stack.consume(1, player);
            }
        } else if ((block == null || player.isShiftKeyDown() || !block.getType().isInteractable()) && PaperMaps.turn(player, hand)) {
            event.setCancelled(true);
        }
    }

    @EventHandler(ignoreCancelled = true)
    public void loot(LootGenerateEvent event) {
        if (event.isPlugin() || !(event.getWorld().getGenerator() instanceof CityGenerator)) {
            return;
        }
        int chance = MapLoot.chance(event.getLootTable().getKey().getNamespace(), event.getLootTable().getKey().getKey());
        if (chance > 0 && ThreadLocalRandom.current().nextInt(100) < chance) {
            var map = PaperGame.item(Items.FILLED_MAP, "region_map", "Regional Map", 1);
            event.getLoot().add(CraftItemStack.asBukkitCopy(map));
        }
    }

    @EventHandler(ignoreCancelled = true)
    public void breakSocket(BlockBreakEvent event) {
        if (socket(event.getBlock()) && event.getPlayer().getGameMode() != GameMode.CREATIVE) {
            event.setCancelled(true);
        }
    }

    @EventHandler(ignoreCancelled = true)
    public void explode(EntityExplodeEvent event) {
        event.blockList().removeIf(CityItemsListener::socket);
    }

    @EventHandler(ignoreCancelled = true)
    public void explode(BlockExplodeEvent event) {
        event.blockList().removeIf(CityItemsListener::socket);
    }

    @EventHandler(ignoreCancelled = true)
    public void push(BlockPistonExtendEvent event) {
        if (event.getBlocks().stream().anyMatch(CityItemsListener::socket)) {
            event.setCancelled(true);
        }
    }

    @EventHandler(ignoreCancelled = true)
    public void pull(BlockPistonRetractEvent event) {
        if (event.getBlocks().stream().anyMatch(CityItemsListener::socket)) {
            event.setCancelled(true);
        }
    }
}
