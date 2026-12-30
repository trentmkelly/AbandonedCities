package io.github.trentmkelly.abandonedcities.mixin;

import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.world.level.levelgen.RandomState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

/** Keeps each dimension's cities next to the noise they were planned from, so both are forgotten together. */
@Mixin(RandomState.class)
abstract class RandomStateMixin implements CityWorld.Keeper {

    @Unique
    private volatile CityWorld abandonedcities$cities;

    @Override
    public CityWorld abandonedcities$get() {
        return abandonedcities$cities;
    }

    @Override
    public void abandonedcities$set(CityWorld cities) {
        abandonedcities$cities = cities;
    }
}
