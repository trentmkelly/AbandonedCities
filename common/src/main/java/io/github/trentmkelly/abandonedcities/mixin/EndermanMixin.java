package io.github.trentmkelly.abandonedcities.mixin;

import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.world.entity.monster.Enderman;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Where a city of the End is whole, its endermen can bear to be looked at. */
@Mixin(Enderman.class)
abstract class EndermanMixin {

    @Inject(method = "isBeingStaredBy", at = @At("HEAD"), cancellable = true)
    private void abandonedcities$bear(Player player, CallbackInfoReturnable<Boolean> info) {
        Enderman self = (Enderman) (Object) this;
        if (self.level().getBiome(self.blockPosition()).is(CityWorld.MENDED_CITY)) {
            info.setReturnValue(false);
        }
    }
}
