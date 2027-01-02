package io.github.trentmkelly.abandonedcities.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import io.github.trentmkelly.abandonedcities.vanilla.Cities;
import net.minecraft.world.level.biome.NoiseBiomeResolver;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.chunk.ProtoChunk;
import net.minecraft.world.level.levelgen.RandomState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/** Cities of the Nether are a biome of their own, which no climate leads to. */
@Mixin(ChunkGenerator.class)
abstract class ChunkGeneratorMixin {

    @ModifyExpressionValue(method = "doCreateNoiseBiomes", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/chunk/ChunkGenerator;decorateBiomeResolver(Lnet/minecraft/world/level/levelgen/blending/Blender;Lnet/minecraft/world/level/chunk/ProtoChunk;Lnet/minecraft/world/level/biome/NoiseBiomeResolver;)Lnet/minecraft/world/level/biome/NoiseBiomeResolver;"))
    private NoiseBiomeResolver abandonedcities$settle(NoiseBiomeResolver biomes, @Local(argsOnly = true) RandomState random,
                                                      @Local(argsOnly = true) ProtoChunk chunk) {
        return Cities.settle((Cities.Keeper) (Object) random, biomes, chunk.getPos());
    }
}
