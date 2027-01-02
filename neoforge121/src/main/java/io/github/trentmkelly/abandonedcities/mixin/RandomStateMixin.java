package io.github.trentmkelly.abandonedcities.mixin;

import io.github.trentmkelly.abandonedcities.vanilla.Cities;
import net.minecraft.world.level.levelgen.RandomState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

/** Keeps each dimension's cities next to the noise they were planned from, so both are forgotten together. */
@Mixin(RandomState.class)
abstract class RandomStateMixin implements Cities.Keeper {

    @Unique
    private volatile Cities abandonedcities$cities;

    @Override
    public Cities abandonedcities$get() {
        return abandonedcities$cities;
    }

    @Override
    public void abandonedcities$set(Cities cities) {
        abandonedcities$cities = cities;
    }
}
