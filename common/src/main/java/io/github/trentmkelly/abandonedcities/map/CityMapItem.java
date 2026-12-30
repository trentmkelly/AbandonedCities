package io.github.trentmkelly.abandonedcities.map;

import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Place;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Style;
import io.github.trentmkelly.abandonedcities.planner.Street;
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
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * A street map of the city it was found in. It is one of the game's own maps underneath, so holding it, item frames
 * and the markers of players all work as usual; only the picture and the icons are ours.
 */
final class CityMapItem extends MapItem {

    private static final String[] ARROWS = {"↑", "↗", "→", "↘", "↓", "↙", "←", "↖"};
    private static final int NEARBY = 3;
    private static final int TICKS_PER_LOOK = 10;
    /** How far down somebody looks, in degrees, before the map is held up in full. */
    private static final int RAISED = 25;

    CityMapItem(Properties properties) {
        super(properties);
    }

    @Override
    public void inventoryTick(ItemStack stack, ServerLevel level, Entity owner, EquipmentSlot slot) {
        super.inventoryTick(stack, level, owner, slot);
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
        OpenSheet open = stack.get(CityItems.OPEN_SHEET);
        if (open == null) {
            open = new OpenSheet(city.x(), city.z(), map.sheet(Style.CITY, player.getX(), player.getZ(), null));
            name(stack, map);
        } else if (held) {
            open = open.turnedTo(map.sheet(open.sheet().style(), player.getX(), player.getZ(), open.sheet()));
        }
        show(stack, level, open, map);
        if (held && look) {
            // Looking down lifts the map to where this text appears, so it is written in ink instead of light
            boolean raised = player.getXRot() > RAISED && player.getItemInHand(InteractionHand.OFF_HAND).isEmpty();
            player.sendOverlayMessage(new Guide(raised).whereabouts(map, open.sheet(), player.getX(), player.getZ()));
        }
    }

    /** Turns the map over to its next sheet. */
    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(level instanceof ServerLevel server) || !(player instanceof ServerPlayer reader)) {
            return InteractionResult.SUCCESS;
        }
        ItemStack stack = player.getItemInHand(hand);
        CityWorld cities = CityWorld.of(server);
        City city = cities == null ? null : cityOf(stack, cities, player, true);
        if (city == null) {
            reader.sendOverlayMessage(Component.translatable("abandonedcities.map.nowhere"));
            return InteractionResult.FAIL;
        }
        CityMap map = PrintedMaps.of(server).survey(cities.planner(), city);
        OpenSheet open = stack.get(CityItems.OPEN_SHEET);
        if (map == null || open == null) {
            reader.sendOverlayMessage(Component.translatable("abandonedcities.map.reading"));
            return InteractionResult.SUCCESS;
        }
        Style next = switch (open.sheet().style()) {
            case CITY -> Style.DISTRICT;
            case DISTRICT -> map.hasSubway() ? Style.SUBWAY : Style.CITY;
            case SUBWAY -> Style.CITY;
        };
        show(stack, server, open.turnedTo(map.sheet(next, player.getX(), player.getZ(), null)), map);
        return InteractionResult.SUCCESS;
    }

    /** The city on the map, or the one around whoever unfolds it for the first time. */
    private static City cityOf(ItemStack stack, CityWorld cities, Player player, boolean search) {
        OpenSheet open = stack.get(CityItems.OPEN_SHEET);
        if (open == null) {
            return search ? PrintedMaps.nearest(cities, player.getX(), player.getZ()) : null;
        }
        List<City> there = cities.planner().citiesIn(open.cityX(), open.cityZ(), open.cityX(), open.cityZ());
        return there.isEmpty() ? null : there.getFirst();
    }

    private static void show(ItemStack stack, ServerLevel level, OpenSheet open, CityMap map) {
        if (!open.equals(stack.get(CityItems.OPEN_SHEET))) {
            stack.set(CityItems.OPEN_SHEET, open);
        }
        // Until the new sheet is ready, the old one stays in view
        MapId id = PrintedMaps.of(level).print(level, open, map);
        if (id != null && !id.equals(stack.get(DataComponents.MAP_ID))) {
            stack.set(DataComponents.MAP_ID, id);
            stack.set(DataComponents.MAP_DECORATIONS, icons(map, open.sheet()));
        }
    }

    private static MapDecorations icons(CityMap map, Sheet sheet) {
        List<Place> places = map.placesOn(sheet);
        List<Street.Vec> spots = map.iconsOn(sheet);
        Map<String, MapDecorations.Entry> icons = new LinkedHashMap<>();
        for (int i = 0; i < places.size(); i++) {
            // Icons are upside down unless turned around
            icons.put("place" + i, new MapDecorations.Entry(CityItems.icon(places.get(i).id()), spots.get(i).x(), spots.get(i).z(), 180));
        }
        return new MapDecorations(icons);
    }

    private static void name(ItemStack stack, CityMap map) {
        City city = map.city();
        stack.set(DataComponents.ITEM_NAME, Component.translatable("item.abandonedcities.city_map.of", city.name()));
        List<Component> lines = new ArrayList<>();
        lines.add(line(Component.literal(city.identity().purpose().name()), ChatFormatting.GRAY));
        lines.add(line(Component.translatable("abandonedcities.map.landmarks"), ChatFormatting.GRAY));
        Map<String, Integer> counts = new LinkedHashMap<>();
        map.landmarks().stream().filter(place -> !place.id().equals("square")).forEach(place -> counts.merge(place.name(), 1, Integer::sum));
        counts.forEach((name, count) -> lines.add(line(Component.literal(" ").append(count == 1 ? Component.literal(name)
                : Component.translatable("abandonedcities.map.several", name, count)), ChatFormatting.DARK_AQUA)));
        lines.add(line(Component.translatable("abandonedcities.map.hint"), ChatFormatting.DARK_GRAY));
        stack.set(DataComponents.LORE, new ItemLore(lines));
    }

    private static Component line(MutableComponent text, ChatFormatting colour) {
        return text.withStyle(style -> style.withItalic(false).withColor(colour));
    }

    /** Tells readers what is close by. */
    private record Guide(boolean inInk) {

        private static final int INK = 0x2B1A12;
        private static final int RED_INK = 0x9A1E10;

        Component whereabouts(CityMap map, Sheet sheet, double x, double z) {
            City city = map.city();
            double far = Math.hypot(city.x() - x, city.z() - z);
            if (far > city.radius() * 1.5) {
                return away(city.name(), far, new Place("", "", city.x(), city.z(), 0, 0, 0, 0).directionFrom(x, z));
            }
            boolean subway = sheet.style() == Style.SUBWAY;
            MutableComponent text = Component.empty();
            // One of each kind says more than three police stations
            Set<String> seen = new HashSet<>();
            for (Place place : CityMap.nearest(subway ? map.stations() : map.landmarks(), x, z, Integer.MAX_VALUE)) {
                if (seen.size() == NEARBY || !seen.add(subway ? place.name() : place.id())) {
                    continue;
                }
                if (seen.size() > 1) {
                    text.append(paint(Component.literal("  ·  "), ChatFormatting.DARK_GRAY, INK));
                }
                double distance = place.distanceTo(x, z);
                text.append(distance < 1 ? paint(Component.translatable("abandonedcities.map.here", place.name()), ChatFormatting.GOLD, RED_INK)
                        : away(place.name(), distance, place.directionFrom(x, z)));
            }
            return text;
        }

        private Component away(String name, double distance, int direction) {
            return paint(Component.translatable("abandonedcities.map.away", name,
                    paint(Component.literal(ARROWS[direction]), ChatFormatting.GOLD, RED_INK),
                    paint(Component.literal(Integer.toString((int) distance)), ChatFormatting.GRAY, INK)), ChatFormatting.WHITE, INK);
        }

        private Component paint(MutableComponent text, ChatFormatting light, int ink) {
            return text.withStyle(style -> inInk ? style.withColor(ink).withoutShadow() : style.withColor(light));
        }
    }
}
