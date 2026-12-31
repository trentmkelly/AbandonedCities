package io.github.trentmkelly.abandonedcities.mixin;

import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.GeodeFeature;
import net.minecraft.world.level.levelgen.feature.MonsterRoomFeature;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Geodes and dungeons are hollow, so one of them beside a hidden city would be a hole in its wall. */
@Mixin({GeodeFeature.class, MonsterRoomFeature.class})
abstract class BurrowMixin {

    @Inject(method = "place", at = @At("HEAD"), cancellable = true)
    private void abandonedcities$skip(FeaturePlaceContext<?> context, CallbackInfoReturnable<Boolean> info) {
        CityWorld cities = CityWorld.of(context.level().getLevel());
        if (cities != null && cities.isBesideHidden(context.origin())) {
            info.setReturnValue(false);
        }
    }
}
