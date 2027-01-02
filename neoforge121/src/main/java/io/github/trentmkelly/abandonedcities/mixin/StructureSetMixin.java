package io.github.trentmkelly.abandonedcities.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import io.github.trentmkelly.abandonedcities.vanilla.Cities;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.tags.StructureTags;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.GenerationStep;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.BuiltinStructures;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** See the one for newer versions, where the game decides for whole sets of structures at once. */
@Mixin(ChunkGenerator.class)
abstract class StructureSetMixin {
    @Inject(method = "tryGenerateStructure", at = @At("HEAD"), cancellable = true)
    private void abandonedcities$skip(CallbackInfoReturnable<Boolean> info, @Local(argsOnly = true) RandomState random,
                                       @Local(argsOnly = true) ChunkPos pos, @Local(argsOnly = true) StructureSet.StructureSelectionEntry entry) {
        CityWorld cities = Cities.known(random);
        if (cities == null) {
            return;
        }
        var structure = entry.structure();
        var step = structure.value().step();
        if (cities.excludes(pos.x, pos.z, step == GenerationStep.Decoration.SURFACE_STRUCTURES, step == GenerationStep.Decoration.STRONGHOLDS,
                structure.is(StructureTags.VILLAGE), structure.is(BuiltinStructures.END_CITY))) {
            info.setReturnValue(false);
        }
    }
}
