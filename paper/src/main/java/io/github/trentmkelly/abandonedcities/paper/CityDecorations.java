package io.github.trentmkelly.abandonedcities.paper;

import com.mojang.serialization.MapCodec;
import io.github.trentmkelly.abandonedcities.vanilla.Cities;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeGenerationSettings;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseColumn;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import net.minecraft.world.level.levelgen.feature.GeodeFeature;
import net.minecraft.world.level.levelgen.feature.LakeFeature;
import net.minecraft.world.level.levelgen.feature.MonsterRoomFeature;
import net.minecraft.world.level.levelgen.placement.PlacedFeature;
import net.minecraft.world.level.levelgen.placement.PlacementContext;
import net.minecraft.world.level.levelgen.placement.PlacementFilter;
import org.bukkit.craftbukkit.generator.CraftLimitedRegion;
import org.bukkit.craftbukkit.generator.CustomWorldChunkManager;
import org.bukkit.generator.BlockPopulator;
import org.bukkit.generator.LimitedRegion;
import org.bukkit.generator.WorldInfo;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BiConsumer;
import java.util.function.Function;

/**
 * Runs Paper's normal decoration pass once, with the same three vetoes as the loader mixins.
 * Keep the feature order and identity shared between biomes, since feature indices seed the RNG.
 * No registry mutation and no copying of vanilla placement logic.
 */
final class CityDecorations extends ChunkGenerator {
    private final ChunkGenerator terrain;

    CityDecorations(ChunkGenerator terrain) {
        super(terrain.getBiomeSource() instanceof CustomWorldChunkManager source ? source.vanillaBiomeSource : terrain.getBiomeSource(),
                filtered(terrain));
        this.terrain = terrain;
    }

    BlockPopulator populator() {
        return new BlockPopulator() {
            @Override
            public void populate(WorldInfo world, Random random, int x, int z, LimitedRegion area) {
                var region = (WorldGenRegion) ((CraftLimitedRegion) area).getHandle();
                addVanillaDecorations(region, region.getChunk(x, z), region.getLevel().structureManager().forWorldGenRegion(region));
            }
        };
    }

    private static Function<Holder<Biome>, BiomeGenerationSettings> filtered(ChunkGenerator terrain) {
        Map<Holder<Biome>, BiomeGenerationSettings> settings = new ConcurrentHashMap<>();
        Map<Holder<PlacedFeature>, Holder<PlacedFeature>> features = new ConcurrentHashMap<>();
        return biome -> settings.computeIfAbsent(biome, key -> {
            var original = terrain.getBiomeGenerationSettings(key);
            var builder = new BiomeGenerationSettings.PlainBuilder();
            original.getCarvers().forEach(builder::addCarver);
            var steps = original.features();
            for (int step = 0; step < steps.size(); step++) {
                for (var feature : steps.get(step)) {
                    builder.addFeature(step, features.computeIfAbsent(feature, CityDecorations::guard));
                }
            }
            return builder.build();
        });
    }

    private static Holder<PlacedFeature> guard(Holder<PlacedFeature> holder) {
        var placed = holder.value();
        var feature = placed.feature().value();
        boolean lake = feature instanceof LakeFeature;
        if (!lake && !(feature instanceof GeodeFeature) && !(feature instanceof MonsterRoomFeature)) {
            return holder;
        }
        var modifiers = new ArrayList<>(placed.placement());
        modifiers.add(new ClearOfCities(lake));
        return Holder.direct(new PlacedFeature(placed.feature(), List.copyOf(modifiers)));
    }

    private record ClearOfCities(boolean lake) implements PlacementFilter {
        @Override
        public boolean shouldPlace(PlacementContext context, RandomSource random, BlockPos pos) {
            CityWorld cities = Cities.of(context.level().getLevel());
            return cities == null || !(lake ? cities.isInTheWay(pos.getX(), pos.getY(), pos.getZ()) : cities.isBesideHidden(pos.getX(), pos.getY(), pos.getZ()));
        }

        @Override public MapCodec<ClearOfCities> codec() { return MapCodec.unit(this); }
    }

    // This object is only used during decoration. Terrain queries still belong to the level's generator.
    @Override public int getGenDepth() { return terrain.getGenDepth(); }
    @Override public int getSeaLevel() { return terrain.getSeaLevel(); }
    @Override public int getMinY() { return terrain.getMinY(); }
    @Override public void spawnOriginalMobs(WorldGenRegion region) { terrain.spawnOriginalMobs(region); }

    @Override
    public NoiseColumn getBaseColumn(int x, int z, LevelHeightAccessor height, RandomState random) {
        return terrain.getBaseColumn(x, z, height, random);
    }

    @Override
    public CompletableFuture<ChunkAccess> buildTerrain(ChunkAccess chunk, Blender blender, RandomState random,
            StructureManager structures, WorldGenRegion region, Set<Holder<Biome>> possible) {
        return terrain.buildTerrain(chunk, blender, random, structures, region, possible);
    }

    @Override
    public void addDebugScreenInfo(BiConsumer<String, String> facts, RandomState random, BlockPos pos, SamplerContext sampler) {
        terrain.addDebugScreenInfo(facts, random, pos, sampler);
    }

    @Override protected MapCodec<CityDecorations> codec() { throw new UnsupportedOperationException("Not a world preset"); }
}
