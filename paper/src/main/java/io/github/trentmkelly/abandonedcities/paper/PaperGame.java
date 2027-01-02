package io.github.trentmkelly.abandonedcities.paper;

import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.map.OpenSheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.vanilla.Cities;
import io.github.trentmkelly.abandonedcities.vanilla.VanillaGame;
import io.github.trentmkelly.abandonedcities.worldgen.Config;
import io.github.trentmkelly.abandonedcities.worldgen.Rule;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import org.bukkit.Bukkit;
import org.bukkit.craftbukkit.generator.CustomChunkGenerator;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;

import java.nio.file.Path;
import java.util.Map;

public final class PaperGame extends VanillaGame {
    @Override
    public String name() {
        return "Paper " + Bukkit.getMinecraftVersion();
    }

    @Override
    public Path configFolder() {
        return JavaPlugin.getPlugin(CitiesPlugin.class).getDataFolder().toPath();
    }

    @Override
    protected Cities.Keeper keeper(ServerLevel level, RandomState random) {
        return level.getWorld().getGenerator() instanceof CityGenerator generator ? generator : null;
    }

    @Override
    protected ChunkGenerator generator(ServerLevel level) {
        return ((CustomChunkGenerator) level.getChunkSource().getGenerator()).getDelegate();
    }

    /** A plugin cannot add game rules, so the config file holds for all worlds. */
    @Override
    protected int setting(ServerLevel level, Rule rule) {
        return Config.of(rule);
    }

    @Override
    protected void socket(ChunkAccess chunk, BlockPos pos) {
        chunk.persistentDataContainer.set(CityItemsListener.socketKey(pos), PersistentDataType.BOOLEAN, true);
    }

    @Override
    protected ItemStack crystal() {
        return item(Items.AMETHYST_SHARD, "warm_crystal", "Warm Crystal", 16);
    }

    static ItemStack item(Item item, String kind, String name, int stackSize) {
        ItemStack stack = new ItemStack(item);
        stack.set(DataComponents.ITEM_NAME, Component.literal(name));
        stack.set(DataComponents.MAX_STACK_SIZE, stackSize);
        if (item == Items.AMETHYST_SHARD) {
            stack.set(DataComponents.RARITY, Rarity.UNCOMMON);
        } else {
            stack.set(DataComponents.TOOLTIP_DISPLAY, TooltipDisplay.DEFAULT.withHidden(DataComponents.MAP_ID, true));
        }
        CustomData.update(DataComponents.CUSTOM_DATA, stack, tag -> tag.putString("abandonedcities", kind));
        return stack;
    }

    /** Clients without the mod cannot know its blocks. */
    @Override
    public BlockKind block(String id, Map<String, String> properties, boolean lenient) {
        if (id.equals("abandonedcities:crystal_socket")) {
            boolean filled = "true".equals(properties.get("filled"));
            return super.block(filled ? "minecraft:pearlescent_froglight" : "minecraft:reinforced_deepslate", Map.of(), lenient);
        }
        return super.block(id, properties, lenient);
    }

    @Override
    protected OpenSheet sheet(ItemStack stack) {
        return PaperMaps.sheet(stack);
    }

    @Override
    protected void sheet(ItemStack stack, OpenSheet sheet) {
        PaperMaps.sheet(stack, sheet);
    }

    @Override
    protected void mark(ItemStack stack, CityMap map, CityMap.Sheet sheet) {
    }

    @Override
    public void drawSymbols(byte[] picture, CityMap map, CityMap.Sheet sheet) {
        PaperMaps.drawSymbols(picture, map, sheet);
    }
}
