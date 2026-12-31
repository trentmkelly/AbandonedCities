package io.github.trentmkelly.abandonedcities.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.status.ChunkStatusTasks;
import net.minecraft.world.level.chunk.status.WorldGenContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(ChunkStatusTasks.class)
abstract class ChunkStatusTasksMixin {
    @Inject(method = "generateStructureStarts", at = @At("HEAD"))
    private static void abandonedcities$prepare(CallbackInfoReturnable<?> info, @Local(argsOnly = true) WorldGenContext context) {
        CityWorld.of(context.level());
    }

    // 1.21.1 has separate synchronous surface and carver stages. The next stage primes the final heightmaps.
    @Inject(method = "generateCarvers", at = @At("RETURN"))
    private static void abandonedcities$build(CallbackInfoReturnable<?> info, @Local(argsOnly = true) WorldGenContext context,
                                               @Local(argsOnly = true) ChunkAccess chunk) {
        CityWorld cities = CityWorld.of(context.level());
        if (cities != null) cities.build(context.level(), chunk);
    }
}
