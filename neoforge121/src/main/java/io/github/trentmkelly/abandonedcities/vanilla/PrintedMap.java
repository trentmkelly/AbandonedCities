package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.game.Leaf;
import io.github.trentmkelly.abandonedcities.game.Text;
import io.github.trentmkelly.abandonedcities.map.CityMaps;
import io.github.trentmkelly.abandonedcities.map.OpenSheet;
import io.github.trentmkelly.abandonedcities.map.RegionMaps;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.Street;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.item.component.MapDecorations;
import net.minecraft.world.level.saveddata.maps.MapId;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** An item that is one of our maps. */
public record PrintedMap(ItemStack stack) implements Leaf {

    /**
     * Has to be called in every tick for each map that somebody carries.
     *
     * @param region  whether it is a map of the region instead of one of a city
     * @param held    whether it is in one of their hands
     */
    public static void carry(ItemStack stack, boolean region, ServerPlayer player, boolean held) {
        ServerWorld world = ServerWorld.of(player.serverLevel());
        if (region) {
            RegionMaps.carry(new PrintedMap(stack), world, new Carrier(player), held);
        } else {
            CityMaps.carry(new PrintedMap(stack), world, new Carrier(player), held);
        }
    }

    /** Turns the map of a city over. */
    public static boolean turn(ItemStack stack, ServerPlayer player) {
        return CityMaps.turn(new PrintedMap(stack), ServerWorld.of(player.serverLevel()), new Carrier(player));
    }

    @Override
    public OpenSheet sheet() {
        return stack.get(CityItems.OPEN_SHEET);
    }

    @Override
    public void turnTo(OpenSheet sheet) {
        stack.set(CityItems.OPEN_SHEET, sheet);
    }

    @Override
    public int number() {
        MapId id = stack.get(DataComponents.MAP_ID);
        return id == null ? -1 : id.id();
    }

    @Override
    public void show(int number) {
        stack.set(DataComponents.MAP_ID, new MapId(number));
    }

    @Override
    public void mark(CityMap map, CityMap.Sheet sheet) {
        List<CityMap.Place> places = map.placesOn(sheet);
        List<Street.Vec> spots = map.iconsOn(sheet);
        Map<String, MapDecorations.Entry> icons = new LinkedHashMap<>();
        for (int i = 0; i < places.size(); i++) {
            // Icons are upside down unless turned around
            icons.put("place" + i, new MapDecorations.Entry(CityItems.icon(places.get(i).id()), spots.get(i).x(), spots.get(i).z(), 180));
        }
        stack.set(DataComponents.MAP_DECORATIONS, new MapDecorations(icons));
    }

    @Override
    public void title(Text title) {
        stack.set(DataComponents.ITEM_NAME, Texts.of(title));
    }

    @Override
    public void notes(List<Text> lines) {
        stack.set(DataComponents.LORE, new ItemLore(lines.stream().map(Texts::upright).toList()));
    }
}
