package io.github.trentmkelly.abandonedcities.sun;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.map.CityItems;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.block.sounds.BlockSoundSets;
import net.minecraft.world.level.block.state.BlockBehaviour;

/** What keeps the sun of a hidden city alight. */
public final class SunItems {

    private static final Identifier CRYSTAL = Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "warm_crystal");
    private static final Identifier SOCKET = Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "crystal_socket");
    private static final float UNBREAKABLE = -1;
    private static final float BLAST_PROOF = 3600000;

    private SunItems() {
    }

    public static void register(CityItems.Registrar registrar) {
        registrar.add(Registries.BLOCK, SOCKET, () -> new CrystalSocketBlock(BlockBehaviour.Properties.of().setId(ResourceKey.create(Registries.BLOCK, SOCKET))
                .strength(UNBREAKABLE, BLAST_PROOF).noLootTable().sound(BlockSoundSets.COPPER).lightLevel(state -> state.getValue(CrystalSocketBlock.FILLED) ? 12 : 0)));
        registrar.add(Registries.ITEM, CRYSTAL, () -> new Item(new Item.Properties().setId(ResourceKey.create(Registries.ITEM, CRYSTAL)).stacksTo(16).rarity(Rarity.UNCOMMON)));
    }

    public static Item crystal() {
        return BuiltInRegistries.ITEM.getValue(CRYSTAL);
    }
}
