package io.github.trentmkelly.abandonedcities.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.vanilla.CityItems;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * In the Nether the game spins the markers of players on purpose. Our maps were printed there, so theirs keep still. Also lets
 * maps be wider than the game's own, which it would otherwise shrink when a world is loaded.
 */
@Mixin(MapItemSavedData.class)
abstract class MapItemSavedDataMixin {

    @Unique
    private boolean abandonedcities$steady;

    @ModifyArg(method = "<init>(Lnet/minecraft/resources/ResourceKey;IIBLjava/nio/ByteBuffer;ZZZLjava/util/List;Ljava/util/List;)V",
            at = @At(value = "INVOKE", target = "Ljava/lang/Math;clamp(JII)I"), index = 2)
    private static int abandonedcities$allowWider(int widest) {
        return CityMap.WIDEST;
    }

    @Inject(method = "tickCarriedBy", at = @At("HEAD"))
    private void abandonedcities$recognize(CallbackInfo info, @Local(argsOnly = true) ItemStack stack) {
        abandonedcities$steady = CityItems.isPrinted(stack);
    }

    @ModifyExpressionValue(method = "calculateRotation", at = @At(value = "FIELD",
            target = "Lnet/minecraft/world/level/saveddata/maps/MapItemSavedData;dimension:Lnet/minecraft/resources/ResourceKey;"))
    private ResourceKey<Level> abandonedcities$holdStill(ResourceKey<Level> dimension) {
        return abandonedcities$steady ? Level.OVERWORLD : dimension;
    }
}
