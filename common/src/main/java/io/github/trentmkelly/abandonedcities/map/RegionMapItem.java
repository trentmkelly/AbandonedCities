package io.github.trentmkelly.abandonedcities.map;

import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.RegionMap;
import io.github.trentmkelly.abandonedcities.platform.Platform;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.level.saveddata.maps.MapId;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;

import java.util.Comparator;
import java.util.List;

/** A road map of the land around the place where somebody first unfolded it. */
final class RegionMapItem extends MapItem {

    RegionMapItem(Properties properties) {
        super(properties);
    }

    @Override
    public void inventoryTick(ItemStack stack, ServerLevel level, Entity owner, EquipmentSlot slot) {
        super.inventoryTick(stack, level, owner, slot);
        read(stack, level, owner, slot);
    }

    static void read(ItemStack stack, ServerLevel level, Entity owner, EquipmentSlot slot) {
        boolean held = slot == EquipmentSlot.MAINHAND || slot == EquipmentSlot.OFFHAND;
        boolean blank = !stack.has(DataComponents.MAP_ID);
        boolean look = (owner.tickCount + owner.getId()) % CityMapItem.TICKS_PER_LOOK == 0;
        if (!(owner instanceof ServerPlayer player) || !look || !held && !blank) {
            return;
        }
        CityWorld cities = CityWorld.of(level);
        MapItemSavedData data = MapItem.getSavedData(stack, level);
        // Means nothing in other dimensions
        if (cities == null || data != null && data.dimension != level.dimension()) {
            return;
        }
        Planner planner = cities.planner();
        OpenSheet open = Platform.INSTANCE.openSheet(stack);
        if (open == null) {
            Sheet sheet = RegionMap.sheet(planner, player.getX(), player.getZ());
            open = new OpenSheet(sheet.centreX(), sheet.centreZ(), sheet);
            Platform.INSTANCE.openSheet(stack, open);
        }
        Sheet sheet = open.sheet();
        if (data == null) {
            MapId id = PrintedMaps.of(level).print(level, open, null, () -> RegionMap.of(planner, sheet).draw());
            if (id != null) {
                stack.set(DataComponents.MAP_ID, id);
                describe(stack, citiesOn(planner, sheet));
            } else if (held) {
                player.sendOverlayMessage(MapText.text("abandonedcities.map.reading"));
            }
        } else if (held) {
            player.sendOverlayMessage(Guide.of(player).whereabouts(citiesOn(planner, sheet), player.getX(), player.getZ()));
        }
    }

    private static List<City> citiesOn(Planner planner, Sheet sheet) {
        return RegionMap.of(planner, sheet).cities();
    }

    private static void describe(ItemStack stack, List<City> cities) {
        cities.stream().max(Comparator.comparingInt(City::radius)).ifPresent(largest -> stack.set(DataComponents.LORE, new ItemLore(List.of(
                CityMapItem.line(MapText.text("abandonedcities.region_map.around", largest.name()), ChatFormatting.GRAY),
                CityMapItem.line(MapText.text("abandonedcities.region_map.cities", cities.size()), ChatFormatting.DARK_AQUA)))));
    }
}
