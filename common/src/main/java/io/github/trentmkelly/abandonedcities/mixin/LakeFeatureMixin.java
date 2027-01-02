package io.github.trentmkelly.abandonedcities.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import io.github.trentmkelly.abandonedcities.vanilla.Cities;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.levelgen.feature.LakeFeature;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Lakes of lava dig themselves into anything solid, including streets, cellars and subways. */
@Mixin(LakeFeature.class)
abstract class LakeFeatureMixin {

    @Inject(method = "place", at = @At("HEAD"), cancellable = true)
    private void abandonedcities$skip(CallbackInfoReturnable<Boolean> info, @Local(argsOnly = true) WorldGenLevel level, @Local(argsOnly = true) BlockPos pos) {
        CityWorld cities = Cities.of(level.getLevel());
        if (cities != null && cities.isInTheWay(pos.getX(), pos.getY(), pos.getZ())) {
            info.setReturnValue(false);
        }
    }
}
