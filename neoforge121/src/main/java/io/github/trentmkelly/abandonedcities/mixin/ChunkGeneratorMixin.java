package io.github.trentmkelly.abandonedcities.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import io.github.trentmkelly.abandonedcities.vanilla.Cities;
import net.minecraft.world.level.biome.BiomeResolver;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/** Cities of the Nether are a biome of their own, which no climate leads to. */
@Mixin(NoiseBasedChunkGenerator.class)
abstract class ChunkGeneratorMixin {
    @ModifyExpressionValue(method = "doCreateBiomes", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/levelgen/BelowZeroRetrogen;getBiomeResolver(Lnet/minecraft/world/level/biome/BiomeResolver;Lnet/minecraft/world/level/chunk/ChunkAccess;)Lnet/minecraft/world/level/biome/BiomeResolver;"))
    private BiomeResolver abandonedcities$settle(BiomeResolver base, @Local(argsOnly = true) RandomState random,
                                                  @Local(argsOnly = true) ChunkAccess chunk) {
        return Cities.settle((Cities.Keeper) (Object) random, base, chunk.getPos());
    }
}
