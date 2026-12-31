package io.github.trentmkelly.abandonedcities.map;

import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Place;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Style;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.Street;
import io.github.trentmkelly.abandonedcities.platform.Platform;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.item.component.MapDecorations;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.maps.MapId;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * A street map of the city it was found in. It is one of the game's own maps underneath, so holding it, item frames
 * and the markers of players all work as usual; only the picture and the icons are ours.
 */
final class CityMapItem extends MapItem {

    static final int TICKS_PER_LOOK = 10;

    CityMapItem(Properties properties) {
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
        boolean look = (owner.tickCount + owner.getId()) % TICKS_PER_LOOK == 0;
        if (!(owner instanceof ServerPlayer player) || !look && !blank || !held && !blank) {
            return;
        }
        CityWorld cities = CityWorld.of(level);
        City city = cities == null ? null : cityOf(stack, cities, player, look);
        CityMap map = city == null ? null : PrintedMaps.of(level).survey(cities.planner(), city);
        if (map == null) {
            return;
        }
        OpenSheet open = Platform.INSTANCE.openSheet(stack);
        if (open == null) {
            open = new OpenSheet(city.x(), city.z(), map.sheet(Style.CITY, player.getX(), player.getZ(), null));
            name(stack, map);
        } else if (held) {
            open = open.turnedTo(map.sheet(open.sheet().style(), player.getX(), player.getZ(), open.sheet()));
        }
        show(stack, level, open, map);
        if (held && look) {
            player.sendOverlayMessage(Guide.of(player).whereabouts(map, open.sheet(), player.getX(), player.getZ()));
        }
    }

    /** Turns the map over to its next sheet. */
    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        return turn(level, player, hand);
    }

    static InteractionResult turn(Level level, Player player, InteractionHand hand) {
        if (!(level instanceof ServerLevel server) || !(player instanceof ServerPlayer reader)) {
            return InteractionResult.SUCCESS;
        }
        ItemStack stack = player.getItemInHand(hand);
        CityWorld cities = CityWorld.of(server);
        City city = cities == null ? null : cityOf(stack, cities, player, true);
        if (city == null) {
            reader.sendOverlayMessage(MapText.text("abandonedcities.map.nowhere"));
            return InteractionResult.FAIL;
        }
        CityMap map = PrintedMaps.of(server).survey(cities.planner(), city);
        OpenSheet open = Platform.INSTANCE.openSheet(stack);
        if (map == null || open == null) {
            reader.sendOverlayMessage(MapText.text("abandonedcities.map.reading"));
            return InteractionResult.SUCCESS;
        }
        Style next = switch (open.sheet().style()) {
            case CITY -> Style.DISTRICT;
            case DISTRICT -> map.hasSubway() ? Style.SUBWAY : Style.CITY;
            case SUBWAY, REGION -> Style.CITY;
        };
        show(stack, server, open.turnedTo(map.sheet(next, player.getX(), player.getZ(), null)), map);
        return InteractionResult.SUCCESS;
    }

    /** The city on the map, or the one around whoever unfolds it for the first time. */
    private static City cityOf(ItemStack stack, CityWorld cities, Player player, boolean search) {
        OpenSheet open = Platform.INSTANCE.openSheet(stack);
        if (open == null) {
            return search ? PrintedMaps.nearest(cities, player.getX(), player.getZ()) : null;
        }
        List<City> there = cities.planner().citiesIn(open.cityX(), open.cityZ(), open.cityX(), open.cityZ());
        return there.isEmpty() ? null : there.getFirst();
    }

    private static void show(ItemStack stack, ServerLevel level, OpenSheet open, CityMap map) {
        if (!open.equals(Platform.INSTANCE.openSheet(stack))) {
            Platform.INSTANCE.openSheet(stack, open);
        }
        // Until the new sheet is ready, the old one stays in view
        MapId id = PrintedMaps.of(level).print(level, open, map, () -> map.draw(open.sheet()));
        if (id != null && !id.equals(stack.get(DataComponents.MAP_ID))) {
            stack.set(DataComponents.MAP_ID, id);
            Platform.INSTANCE.markPlaces(stack, map, open.sheet());
        }
    }

    static void markPlaces(ItemStack stack, CityMap map, Sheet sheet) {
        List<Place> places = map.placesOn(sheet);
        List<Street.Vec> spots = map.iconsOn(sheet);
        Map<String, MapDecorations.Entry> icons = new LinkedHashMap<>();
        for (int i = 0; i < places.size(); i++) {
            // Icons are upside down unless turned around
            icons.put("place" + i, new MapDecorations.Entry(CityItems.icon(places.get(i).id()), spots.get(i).x(), spots.get(i).z(), 180));
        }
        stack.set(DataComponents.MAP_DECORATIONS, new MapDecorations(icons));
    }

    private static void name(ItemStack stack, CityMap map) {
        City city = map.city();
        stack.set(DataComponents.ITEM_NAME, MapText.text("item.abandonedcities.city_map.of", city.name()));
        List<Component> lines = new ArrayList<>();
        lines.add(line(Component.literal(city.identity().purpose().name()), ChatFormatting.GRAY));
        lines.add(line(MapText.text("abandonedcities.map.landmarks"), ChatFormatting.GRAY));
        Map<String, Integer> counts = new LinkedHashMap<>();
        map.landmarks().stream().filter(place -> !place.id().equals("square")).forEach(place -> counts.merge(place.name(), 1, Integer::sum));
        counts.forEach((name, count) -> lines.add(line(Component.literal(" ").append(count == 1 ? Component.literal(name)
                : MapText.text("abandonedcities.map.several", name, count)), ChatFormatting.DARK_AQUA)));
        lines.add(line(MapText.text("abandonedcities.map.hint"), ChatFormatting.DARK_GRAY));
        stack.set(DataComponents.LORE, new ItemLore(lines));
    }

    static Component line(MutableComponent text, ChatFormatting colour) {
        return text.withStyle(style -> style.withItalic(false).withColor(colour));
    }
}
