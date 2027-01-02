package io.github.trentmkelly.abandonedcities.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import io.github.trentmkelly.abandonedcities.vanilla.Cities;
import io.github.trentmkelly.abandonedcities.vanilla.ServerWorld;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.status.ChunkStatusTasks;
import net.minecraft.world.level.chunk.status.WorldGenContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.util.concurrent.CompletableFuture;

@Mixin(ChunkStatusTasks.class)
abstract class ChunkStatusTasksMixin {

    @Inject(method = "generateStructureStarts", at = @At("HEAD"))
    private static void abandonedcities$prepare(CallbackInfoReturnable<?> info, @Local(argsOnly = true) WorldGenContext context) {
        Cities.of(context.level());
    }

    /** Builds before heightmaps are taken, so that everything after this sees the city as part of the land. */
    @ModifyExpressionValue(method = "buildTerrain", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/chunk/ChunkGenerator;buildTerrain(Lnet/minecraft/world/level/chunk/ChunkAccess;Lnet/minecraft/world/level/levelgen/blending/Blender;Lnet/minecraft/world/level/levelgen/RandomState;Lnet/minecraft/world/level/StructureManager;Lnet/minecraft/server/level/WorldGenRegion;Ljava/util/Set;)Ljava/util/concurrent/CompletableFuture;"))
    private static CompletableFuture<ChunkAccess> abandonedcities$build(CompletableFuture<ChunkAccess> terrain,
                                                                       @Local(argsOnly = true) WorldGenContext context) {
        CityWorld cities = Cities.of(context.level());
        return cities == null ? terrain : terrain.thenApply(chunk -> {
            cities.build(ServerWorld.of(context.level()).raw(chunk));
            return chunk;
        });
    }
}
