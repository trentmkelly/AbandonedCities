package io.github.trentmkelly.abandonedcities;

import io.github.trentmkelly.abandonedcities.vanilla.CityItems;
import io.github.trentmkelly.abandonedcities.vanilla.Commands;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.fabricmc.fabric.api.loot.v3.LootTableEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.CreativeModeTabs;

import java.util.function.Supplier;

public final class AbandonedCitiesFabric implements ModInitializer {

    @Override
    public void onInitialize() {
        AbandonedCities.init();
        CommandRegistrationCallback.EVENT.register((dispatcher, context, environment) -> Commands.register(dispatcher));
        CityItems.register(AbandonedCitiesFabric::add);
        CreativeModeTabEvents.modifyOutputEvent(CreativeModeTabs.TOOLS_AND_UTILITIES).register(tab -> {
            tab.accept(CityItems.cityMap());
            tab.accept(CityItems.regionMap());
            CityItems.discs().forEach(tab::accept);
        });
        CreativeModeTabEvents.modifyOutputEvent(CreativeModeTabs.INGREDIENTS).register(tab -> tab.accept(CityItems.crystal()));
        LootTableEvents.MODIFY.register((table, builder, source, registries) -> {
            // Data packs that replace a chest know what they want in it
            if (source.isBuiltin()) {
                CityItems.extra(table.identifier()).ifPresent(builder::withPool);
            }
        });
    }

    @SuppressWarnings("unchecked")
    private static <T> void add(ResourceKey<? extends Registry<T>> registry, Identifier id, Supplier<T> value) {
        Registry.register((Registry<T>) BuiltInRegistries.REGISTRY.getValue(registry.identifier()), id, value.get());
    }
}
