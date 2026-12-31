package io.github.trentmkelly.abandonedcities.mixin;

import io.github.trentmkelly.abandonedcities.mend.Mending;
import io.github.trentmkelly.abandonedcities.sun.Suns;
import net.minecraft.server.level.ServerLevel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Gives the suns below the ground, and whatever is being mended, their share of every tick. */
@Mixin(ServerLevel.class)
abstract class ServerLevelMixin {

    @Inject(method = "tick", at = @At("TAIL"))
    private void abandonedcities$shine(CallbackInfo info) {
        Suns.tick((ServerLevel) (Object) this);
        Mending.tick((ServerLevel) (Object) this);
    }
}
