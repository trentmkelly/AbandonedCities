package io.github.trentmkelly.abandonedcities;

import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

@Mod(AbandonedCities.MOD_ID)
public final class AbandonedCitiesNeoForge {

    public AbandonedCitiesNeoForge() {
        AbandonedCities.init();
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent event) -> CityCommand.register(event.getDispatcher()));
    }
}
