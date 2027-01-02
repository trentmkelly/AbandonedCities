package io.github.trentmkelly.abandonedcities.vanilla;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.Music;
import io.github.trentmkelly.abandonedcities.map.MapLoot;
import io.github.trentmkelly.abandonedcities.map.OpenSheet;
import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.LandmarkType;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.saveddata.maps.MapDecorationType;
import net.minecraft.world.level.saveddata.maps.MapDecorationTypes;
import net.minecraft.world.level.storage.loot.LootPool;
import net.minecraft.world.level.storage.loot.entries.EmptyLootItem;
import net.minecraft.world.level.storage.loot.entries.LootItem;

import java.util.Arrays;
import java.util.List;
import java.util.Optional;
import java.util.function.Supplier;
import java.util.stream.Stream;

/** Everything the mod adds to the game's registries. */
public final class CityItems {

    /** How each loader takes new entries. Values are only made when their registry is open for them. */
    public interface Registrar {

        <T> void add(ResourceKey<? extends Registry<T>> registry, ResourceLocation id, Supplier<T> value);
    }

    public static final Codec<OpenSheet> SHEET = Codec.unboundedMap(Codec.STRING, Codec.INT).comapFlatMap(saved -> {
        OpenSheet sheet = OpenSheet.load(saved);
        return sheet == null ? DataResult.error(() -> "Not a sheet of a map: " + saved) : DataResult.success(sheet);
    }, OpenSheet::save);

    /** Which map an item is, and which of its sheets is on top. */
    static final DataComponentType<OpenSheet> OPEN_SHEET = DataComponentType.<OpenSheet>builder()
            .persistent(SHEET).networkSynchronized(ByteBufCodecs.fromCodecWithRegistries(SHEET)).build();

    private static final ResourceLocation CITY_MAP = id("city_map");
    private static final ResourceLocation REGION_MAP = id("region_map");
    private static final ResourceLocation CRYSTAL = id("warm_crystal");
    private static final ResourceLocation SOCKET = id("crystal_socket");
    private static final List<String> OTHER_ICONS = List.of("square", "station", "interchange");
    private static final float UNBREAKABLE = -1;
    private static final float BLAST_PROOF = 3600000;

    private CityItems() {
    }

    /** These are not in a registry, but have to be there before any world is. */
    public static void registerRules() {
        CityRules.register();
    }

    public static void register(Registrar registrar) {
        registrar.add(Registries.BLOCK, SOCKET, () -> new CrystalSocketBlock(BlockBehaviour.Properties.of()
                .strength(UNBREAKABLE, BLAST_PROOF).noLootTable().sound(SoundType.COPPER).lightLevel(state -> state.getValue(CrystalSocketBlock.FILLED) ? 12 : 0)));
        registrar.add(Registries.ITEM, CRYSTAL, () -> new Item(new Item.Properties().stacksTo(16).rarity(Rarity.UNCOMMON)));
        registrar.add(Registries.DATA_COMPONENT_TYPE, id("open_sheet"), () -> OPEN_SHEET);
        registrar.add(Registries.ITEM, CITY_MAP, () -> new PrintedMapItem(new Item.Properties(), false));
        registrar.add(Registries.ITEM, REGION_MAP, () -> new PrintedMapItem(new Item.Properties(), true));
        for (String disc : Music.DISCS) {
            registrar.add(Registries.ITEM, id(Music.ITEM + disc), () -> new Item(new Item.Properties().stacksTo(1).rarity(Rarity.RARE)
                    .jukeboxPlayable(ResourceKey.create(Registries.JUKEBOX_SONG, id(disc)))));
        }
        Stream.concat(Arrays.stream(Realm.values()).flatMap(realm -> Catalog.of(realm).landmarks().stream()).map(LandmarkType::id), OTHER_ICONS.stream())
                .forEach(icon -> registrar.add(Registries.MAP_DECORATION_TYPE, id(icon), () -> new MapDecorationType(id(icon), true, MapDecorationType.NO_MAP_COLOR, false, false)));
    }

    public static Item cityMap() {
        return BuiltInRegistries.ITEM.get(CITY_MAP);
    }

    public static Item regionMap() {
        return BuiltInRegistries.ITEM.get(REGION_MAP);
    }

    public static Item crystal() {
        return BuiltInRegistries.ITEM.get(CRYSTAL);
    }

    public static List<Item> discs() {
        return Music.DISCS.stream().map(disc -> BuiltInRegistries.ITEM.get(id(Music.ITEM + disc))).toList();
    }

    /** Whether this is one of our own maps instead of the game's. */
    public static boolean isPrinted(ItemStack stack) {
        return stack.getItem() instanceof PrintedMapItem;
    }

    static Holder<MapDecorationType> icon(String place) {
        return BuiltInRegistries.MAP_DECORATION_TYPE.getHolder(id(place)).<Holder<MapDecorationType>>map(icon -> icon)
                .orElse(MapDecorationTypes.TARGET_POINT);
    }

    /** What to add to one of the game's loot tables, if anything. */
    public static Optional<LootPool.Builder> extra(ResourceLocation table) {
        int chance = MapLoot.chance(table.getNamespace(), table.getPath());
        return chance == 0 ? Optional.empty() : Optional.of(LootPool.lootPool()
                .add(LootItem.lootTableItem(regionMap()).setWeight(chance))
                .add(EmptyLootItem.emptyItem().setWeight(100 - chance)));
    }

    static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(AbandonedCities.MOD_ID, path);
    }
}
