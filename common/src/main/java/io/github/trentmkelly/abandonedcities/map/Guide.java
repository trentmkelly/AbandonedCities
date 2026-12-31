package io.github.trentmkelly.abandonedcities.map;

import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Place;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Sheet;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Style;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;

import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Tells readers what is close by. */
record Guide(boolean inInk) {

    private static final String[] ARROWS = {"↑", "↗", "→", "↘", "↓", "↙", "←", "↖"};
    private static final int NEARBY = 3;
    /** How far down somebody looks, in degrees, before the map is held up in full. */
    private static final int RAISED = 25;
    private static final int INK = 0x2B1A12;
    private static final int RED_INK = 0x9A1E10;

    /** Looking down lifts the map to where this text appears, so it is written in ink instead of light. */
    static Guide of(Player player) {
        return new Guide(player.getXRot() > RAISED && player.getItemInHand(InteractionHand.OFF_HAND).isEmpty());
    }

    Component whereabouts(CityMap map, Sheet sheet, double x, double z) {
        City city = map.city();
        double far = Math.hypot(city.x() - x, city.z() - z);
        if (far > city.radius() * 1.5) {
            return away(city.name(), far, towards(city, x, z));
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
                text.append(gap());
            }
            double distance = place.distanceTo(x, z);
            text.append(distance < 1 ? paint(Component.translatable("abandonedcities.map.here", place.name()), ChatFormatting.GOLD, RED_INK)
                    : away(place.name(), distance, place.directionFrom(x, z)));
        }
        return text;
    }

    /** The closest cities, and how far it is to their outskirts. */
    Component whereabouts(List<City> cities, double x, double z) {
        MutableComponent text = Component.empty();
        List<City> closest = cities.stream().sorted(Comparator.comparingDouble(city -> PrintedMaps.beyond(city, x, z))).limit(NEARBY).toList();
        for (City city : closest) {
            if (city != closest.getFirst()) {
                text.append(gap());
            }
            double distance = PrintedMaps.beyond(city, x, z);
            text.append(distance < 1 ? paint(Component.translatable("abandonedcities.map.here", city.name()), ChatFormatting.GOLD, RED_INK)
                    : away(city.name(), distance, towards(city, x, z)));
        }
        return text;
    }

    private static int towards(City city, double x, double z) {
        return new Place("", "", city.x(), city.z(), 0, 0, 0, 0).directionFrom(x, z);
    }

    private Component gap() {
        return paint(Component.literal("  ·  "), ChatFormatting.DARK_GRAY, INK);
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
