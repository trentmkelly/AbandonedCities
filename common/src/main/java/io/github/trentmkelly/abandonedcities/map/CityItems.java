package io.github.trentmkelly.abandonedcities.map;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.LandmarkType;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.sun.SunItems;
import io.github.trentmkelly.abandonedcities.worldgen.CityRules;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.saveddata.maps.MapDecorationType;
import net.minecraft.world.level.saveddata.maps.MapDecorationTypes;

import java.util.Arrays;
import java.util.List;
import java.util.function.Supplier;
import java.util.stream.Stream;

/** Everything the mod adds to the game's registries. */
public final class CityItems {

    /** How each loader takes new entries. Values are only made when their registry is open for them. */
    public interface Registrar {

        <T> void add(ResourceKey<? extends Registry<T>> registry, Identifier id, Supplier<T> value);
    }

    /** Which map an item is, and which of its sheets is on top. */
    public static final DataComponentType<OpenSheet> OPEN_SHEET = DataComponentType.<OpenSheet>builder()
            .persistent(OpenSheet.CODEC).networkSynchronized(OpenSheet.STREAM_CODEC).ignoreSwapAnimation().build();

    private static final Identifier CITY_MAP = id("city_map");
    private static final Identifier REGION_MAP = id("region_map");
    private static final List<String> OTHER_ICONS = List.of("square", "station", "interchange");

    private CityItems() {
    }

    public static void register(Registrar registrar) {
        for (String rule : List.of("ruined_cities", "city_spacing", "towns", "villager_outposts", "pillager_outposts", "vanilla_villages", "nether_cities", "nether_city_spacing", "nether_city_size",
                "sunken_cities", "sunken_city_spacing", "hidden_cities", "hidden_city_spacing", "hidden_cities_just_left", "repairable_sun", "end_cities", "end_city_spacing", "mendable_end_cities", "vanilla_end_cities")) {
            registrar.add(Registries.GAME_RULE, id(rule), () -> CityRules.ALL.get(rule));
        }
        SunItems.register(registrar);
        registrar.add(Registries.DATA_COMPONENT_TYPE, id("open_sheet"), () -> OPEN_SHEET);
        registrar.add(Registries.ITEM, CITY_MAP, () -> new CityMapItem(map(CITY_MAP)));
        registrar.add(Registries.ITEM, REGION_MAP, () -> new RegionMapItem(map(REGION_MAP)));
        Stream.concat(Arrays.stream(Realm.values()).flatMap(realm -> Catalog.of(realm).landmarks().stream()).map(LandmarkType::id), OTHER_ICONS.stream())
                .forEach(icon -> registrar.add(Registries.MAP_DECORATION_TYPE, id(icon), () -> new MapDecorationType(id(icon), true, false)));
    }

    private static Item.Properties map(Identifier id) {
        return new Item.Properties().setId(ResourceKey.create(Registries.ITEM, id))
                // The number of a city map changes whenever it is turned over, and means nothing to players
                .component(DataComponents.TOOLTIP_DISPLAY, TooltipDisplay.DEFAULT.withHidden(DataComponents.MAP_ID, true));
    }

    public static Item cityMap() {
        return BuiltInRegistries.ITEM.getValue(CITY_MAP);
    }

    public static Item regionMap() {
        return BuiltInRegistries.ITEM.getValue(REGION_MAP);
    }

    /** Whether this is one of our own maps instead of the game's. */
    public static boolean isPrinted(ItemStack stack) {
        return stack.getItem() instanceof CityMapItem || stack.getItem() instanceof RegionMapItem;
    }

    static Holder<MapDecorationType> icon(String place) {
        return BuiltInRegistries.MAP_DECORATION_TYPE.get(id(place)).<Holder<MapDecorationType>>map(icon -> icon)
                .orElse(MapDecorationTypes.TARGET_POINT);
    }

    static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, path);
    }
}
