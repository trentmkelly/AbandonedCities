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
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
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

        <T> void add(ResourceKey<? extends Registry<T>> registry, ResourceLocation id, Supplier<T> value);
    }

    /** Which map an item is, and which of its sheets is on top. */
    public static final DataComponentType<OpenSheet> OPEN_SHEET = DataComponentType.<OpenSheet>builder()
            .persistent(OpenSheet.CODEC).networkSynchronized(OpenSheet.STREAM_CODEC).build();

    private static final ResourceLocation CITY_MAP = id("city_map");
    private static final ResourceLocation REGION_MAP = id("region_map");
    private static final List<String> OTHER_ICONS = List.of("square", "station", "interchange");

    private CityItems() {
    }

    public static void register(Registrar registrar) {
        CityRules.register();
        SunItems.register(registrar);
        registrar.add(Registries.DATA_COMPONENT_TYPE, id("open_sheet"), () -> OPEN_SHEET);
        registrar.add(Registries.ITEM, CITY_MAP, () -> new CityMapItem(new Item.Properties()));
        registrar.add(Registries.ITEM, REGION_MAP, () -> new RegionMapItem(new Item.Properties()));
        Stream.concat(Arrays.stream(Realm.values()).flatMap(realm -> Catalog.of(realm).landmarks().stream()).map(LandmarkType::id), OTHER_ICONS.stream())
                .forEach(icon -> registrar.add(Registries.MAP_DECORATION_TYPE, id(icon), () -> new MapDecorationType(id(icon), true, MapDecorationType.NO_MAP_COLOR, false, false)));
    }

    public static Item cityMap() {
        return BuiltInRegistries.ITEM.get(CITY_MAP);
    }

    public static Item regionMap() {
        return BuiltInRegistries.ITEM.get(REGION_MAP);
    }

    /** Whether this is one of our own maps instead of the game's. */
    public static boolean isPrinted(ItemStack stack) {
        return stack.getItem() instanceof CityMapItem || stack.getItem() instanceof RegionMapItem;
    }

    static Holder<MapDecorationType> icon(String place) {
        return BuiltInRegistries.MAP_DECORATION_TYPE.getHolder(id(place)).<Holder<MapDecorationType>>map(icon -> icon)
                .orElse(MapDecorationTypes.TARGET_POINT);
    }

    static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(AbandonedCities.MOD_ID, path);
    }
}
