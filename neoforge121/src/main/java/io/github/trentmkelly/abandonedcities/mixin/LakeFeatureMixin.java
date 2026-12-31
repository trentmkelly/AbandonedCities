package io.github.trentmkelly.abandonedcities.mixin;

import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.LakeFeature;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Lakes of lava dig themselves into anything solid, including streets, cellars and subways. */
@Mixin(LakeFeature.class)
abstract class LakeFeatureMixin {

    @Inject(method = "place", at = @At("HEAD"), cancellable = true)
    private void abandonedcities$skip(FeaturePlaceContext<?> context, CallbackInfoReturnable<Boolean> info) {
        CityWorld cities = CityWorld.of(context.level().getLevel());
        if (cities != null && cities.isInTheWay(context.origin())) {
            info.setReturnValue(false);
        }
    }
}
