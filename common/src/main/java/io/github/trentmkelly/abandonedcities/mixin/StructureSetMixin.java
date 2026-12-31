package io.github.trentmkelly.abandonedcities.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.tags.StructureTags;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.levelgen.GenerationStep;
import net.minecraft.world.level.levelgen.structure.BuiltinStructures;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Keeps villages, temples and the like from landing on top of a city. Whatever is underground may stay, except in the
 * Nether, where everything is, and close to a sunken or hidden city, which only strongholds may cross.
 * Also leaves out villages and end cities altogether for players who do not want them.
 */
@Mixin(StructureSet.class)
abstract class StructureSetMixin {

    @Inject(method = "tryGenerateStartInChunk", at = @At("HEAD"), cancellable = true)
    private void abandonedcities$skip(CallbackInfoReturnable<StructureStart> info,
                                      @Local(argsOnly = true) ChunkGeneratorStructureState state, @Local(argsOnly = true) ChunkPos pos) {
        CityWorld cities = CityWorld.known(state.randomState());
        boolean surface = cities != null && (cities.realm() == Realm.NETHER || ((StructureSet) (Object) this).structures().stream()
                .anyMatch(entry -> entry.structure().value().step() == GenerationStep.Decoration.SURFACE_STRUCTURES));
        boolean unwanted = surface && !cities.allowsVillages() && ((StructureSet) (Object) this).structures().stream()
                .anyMatch(entry -> entry.structure().is(StructureTags.VILLAGE));
        unwanted |= surface && cities.realm() == Realm.END && (cities.isAmongIslands(pos) || !cities.allowsEndCities() && ((StructureSet) (Object) this).structures().stream()
                .anyMatch(entry -> entry.structure().is(BuiltinStructures.END_CITY)));
        boolean stronghold = ((StructureSet) (Object) this).structures().stream()
                .allMatch(entry -> entry.structure().value().step() == GenerationStep.Decoration.STRONGHOLDS);
        if (unwanted || cities != null && !stronghold && (cities.isSunken(pos) || !surface && cities.isAboveHidden(pos)) || surface && cities.isBuiltUp(pos)) {
            info.setReturnValue(null);
        }
    }
}
