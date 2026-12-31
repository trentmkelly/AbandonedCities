package io.github.trentmkelly.abandonedcities.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.world.level.biome.BiomeResolver;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(NoiseBasedChunkGenerator.class)
abstract class ChunkGeneratorMixin {
    @ModifyExpressionValue(method = "doCreateBiomes", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/levelgen/BelowZeroRetrogen;getBiomeResolver(Lnet/minecraft/world/level/biome/BiomeResolver;Lnet/minecraft/world/level/chunk/ChunkAccess;)Lnet/minecraft/world/level/biome/BiomeResolver;"))
    private BiomeResolver abandonedcities$settle(BiomeResolver base, @Local(argsOnly = true) RandomState random,
                                                  @Local(argsOnly = true) ChunkAccess chunk) {
        CityWorld cities = CityWorld.known(random);
        return cities == null ? base : cities.settle(base, chunk.getPos());
    }
}
