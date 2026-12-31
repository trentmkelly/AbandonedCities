package io.github.trentmkelly.abandonedcities;

import io.github.trentmkelly.abandonedcities.map.CityItems;
import io.github.trentmkelly.abandonedcities.map.MapLoot;
import io.github.trentmkelly.abandonedcities.sun.SunItems;
import net.minecraft.world.item.CreativeModeTabs;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.LootTableLoadEvent;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

@Mod(AbandonedCities.MOD_ID)
public final class AbandonedCitiesNeoForge {

    public AbandonedCitiesNeoForge(IEventBus modBus) {
        AbandonedCities.init();
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent event) -> CityCommand.register(event.getDispatcher()));
        NeoForge.EVENT_BUS.addListener((LootTableLoadEvent event) ->
                MapLoot.extra(event.getName()).ifPresent(pool -> event.getTable().addPool(pool.build())));
        // Asked once for each registry, and ignores entries meant for the others
        modBus.addListener((RegisterEvent event) -> CityItems.register(event::register));
        modBus.addListener((BuildCreativeModeTabContentsEvent event) -> {
            if (event.getTabKey() == CreativeModeTabs.TOOLS_AND_UTILITIES) {
                event.accept(CityItems.cityMap());
                event.accept(CityItems.regionMap());
            } else if (event.getTabKey() == CreativeModeTabs.INGREDIENTS) {
                event.accept(SunItems.crystal());
            }
        });
    }
}
