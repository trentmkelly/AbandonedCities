package io.github.trentmkelly.abandonedcities.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import io.github.trentmkelly.abandonedcities.map.CityItems;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** In the Nether the game spins the markers of players on purpose. City maps were printed there, so theirs keep still. */
@Mixin(MapItemSavedData.class)
abstract class MapItemSavedDataMixin {

    @Unique
    private boolean abandonedcities$steady;

    @Inject(method = "tickCarriedBy", at = @At("HEAD"))
    private void abandonedcities$recognize(CallbackInfo info, @Local(argsOnly = true) ItemStack stack) {
        abandonedcities$steady = CityItems.isCityMap(stack);
    }

    @ModifyExpressionValue(method = "calculateRotation", at = @At(value = "FIELD",
            target = "Lnet/minecraft/world/level/saveddata/maps/MapItemSavedData;dimension:Lnet/minecraft/resources/ResourceKey;"))
    private ResourceKey<Level> abandonedcities$holdStill(ResourceKey<Level> dimension) {
        return abandonedcities$steady ? Level.OVERWORLD : dimension;
    }
}
