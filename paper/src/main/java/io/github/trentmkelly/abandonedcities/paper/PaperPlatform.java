package io.github.trentmkelly.abandonedcities.paper;

import io.github.trentmkelly.abandonedcities.map.PaperMaps;
import io.github.trentmkelly.abandonedcities.platform.Platform;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import io.github.trentmkelly.abandonedcities.worldgen.SavedOptions;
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

public final class PaperPlatform extends PaperMaps implements Platform {
    @Override
    public String name() {
        return "Paper";
    }

    @Override
    public boolean isModLoaded(String name) {
        return Bukkit.getPluginManager().isPluginEnabled(name);
    }

    @Override
    public Path configFolder() {
        return JavaPlugin.getPlugin(CitiesPlugin.class).getDataFolder().toPath();
    }

    @Override
    public CityWorld.Keeper keeper(ServerLevel level, RandomState random) {
        return level.getWorld().getGenerator() instanceof CityGenerator generator ? generator : null;
    }

    @Override
    public ChunkGenerator terrainGenerator(ServerLevel level) {
        return ((CustomChunkGenerator) level.getChunkSource().getGenerator()).getDelegate();
    }

    @Override
    public SavedOptions.Settings settings(ServerLevel level) {
        return ((CityGenerator) level.getWorld().getGenerator()).settings;
    }

    @Override
    public void socket(ChunkAccess chunk, BlockPos pos) {
        chunk.persistentDataContainer.set(CityItemsListener.socketKey(pos), PersistentDataType.BOOLEAN, true);
    }

    @Override
    public ItemStack warmCrystal() {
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

    @Override
    public String block(String name) {
        return switch (name) {
            case "abandonedcities:crystal_socket[filled=false]" -> "minecraft:reinforced_deepslate";
            case "abandonedcities:crystal_socket[filled=true]" -> "minecraft:pearlescent_froglight";
            default -> name;
        };
    }
}
