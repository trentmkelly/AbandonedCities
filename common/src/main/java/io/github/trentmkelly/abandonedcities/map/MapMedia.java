package io.github.trentmkelly.abandonedcities.map;

import io.github.trentmkelly.abandonedcities.planner.CityMap;
import net.minecraft.world.item.ItemStack;

/** How the current platform stores a map's open sheet and displays its symbols. */
public interface MapMedia {
    default OpenSheet openSheet(ItemStack stack) {
        return stack.get(CityItems.OPEN_SHEET);
    }

    default void openSheet(ItemStack stack, OpenSheet open) {
        stack.set(CityItems.OPEN_SHEET, open);
    }

    default void markPlaces(ItemStack stack, CityMap map, CityMap.Sheet sheet) {
        CityMapItem.markPlaces(stack, map, sheet);
    }

    /** Runs on a worker while the sheet is being printed. */
    default void printIcons(byte[] pixels, CityMap map, CityMap.Sheet sheet) {
    }
}
