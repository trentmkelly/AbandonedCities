package io.github.trentmkelly.abandonedcities.mixin;

import io.github.trentmkelly.abandonedcities.vanilla.CityRules;
import net.minecraft.world.level.GameRules;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Hides a rule that only older worlds use, from commands and from the screen with all rules. */
@Mixin(GameRules.Type.class)
abstract class GameRulesTypeMixin {

    @Inject(method = "callVisitor", at = @At("HEAD"), cancellable = true)
    private void abandonedcities$hide(GameRules.GameRuleTypeVisitor visitor, GameRules.Key<?> key, CallbackInfo info) {
        if (key.getId().equals(CityRules.RUINED)) {
            info.cancel();
        }
    }
}
