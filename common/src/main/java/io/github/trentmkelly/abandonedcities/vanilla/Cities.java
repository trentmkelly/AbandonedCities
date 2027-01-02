package io.github.trentmkelly.abandonedcities.vanilla;

import io.github.trentmkelly.abandonedcities.game.CityBiome;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import io.github.trentmkelly.abandonedcities.worldgen.NoiseTerrain;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.NoiseBiomeResolver;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;

import java.util.EnumMap;
import java.util.Map;

/**
 * Finds the cities of a dimension, and plans them when somebody asks for the first time.
 *
 * @param world   null if this dimension has none
 * @param biomes  the game's own objects for those of the mod
 */
public record Cities(CityWorld world, Map<CityBiome, Holder<Biome>> biomes) {

    /** Implemented by {@link RandomState} through a mixin. */
    public interface Keeper {

        /** Null if nobody asked yet. */
        Cities abandonedcities$get();

        void abandonedcities$set(Cities cities);
    }

    private static final Cities NONE = new Cities(null, Map.of());

    /** Null if this dimension has no cities. */
    public static CityWorld of(ServerLevel level) {
        return find(level).world;
    }

    /** Like {@link #of}, for places that do not know the level. Null too if {@link #of} was never asked. */
    public static CityWorld known(RandomState random) {
        Cities cities = ((Keeper) (Object) random).abandonedcities$get();
        return cities == null ? null : cities.world;
    }

    static Cities find(ServerLevel level) {
        RandomState random = level.getChunkSource().randomState();
        Keeper keeper = VanillaGame.get().keeper(level, random);
        if (keeper == null) {
            return NONE;
        }
        Cities cities = keeper.abandonedcities$get();
        if (cities == null) {
            synchronized (random) {
                cities = keeper.abandonedcities$get();
                if (cities == null) {
                    CityWorld world = create(level, random);
                    cities = world == null ? NONE : new Cities(world, biomes(level));
                    keeper.abandonedcities$set(cities);
                }
            }
        }
        return cities;
    }

    private static CityWorld create(ServerLevel level, RandomState random) {
        Realm realm = realm(level);
        if (realm == null || !(VanillaGame.get().generator(level) instanceof NoiseBasedChunkGenerator generator)) {
            return null;
        }
        ServerWorld world = ServerWorld.of(level);
        NoiseGeneratorSettings settings = generator.generatorSettings().value();
        int minY = settings.noiseSettings().minY();
        int height = settings.noiseSettings().height();
        return switch (realm) {
            case OVERWORLD -> CityWorld.overworld(world, new NoiseTerrain(sampler(random, settings.noiseRouter().depth()),
                    sampler(random, settings.noiseRouter().temperature()), sampler(random, settings.noiseRouter().vegetation()), settings.seaLevel()));
            case NETHER -> CityWorld.nether(world, settings.seaLevel(), minY, height);
            case END -> CityWorld.end(world, new VanillaIslands(random, settings), minY, height);
        };
    }

    private static NoiseTerrain.Sampler sampler(RandomState random, DensityFunction function) {
        DensitySampler sampler = random.getSampler(function);
        return (x, y, z) -> sampler.sampleValue(SamplerContext.EMPTY_UNCACHED, x, y, z);
    }

    private static Map<CityBiome, Holder<Biome>> biomes(ServerLevel level) {
        Map<CityBiome, Holder<Biome>> biomes = new EnumMap<>(CityBiome.class);
        for (CityBiome biome : CityBiome.values()) {
            biomes.put(biome, level.registryAccess().lookupOrThrow(Registries.BIOME).getOrThrow(key(biome)));
        }
        return biomes;
    }

    public static ResourceKey<Biome> key(CityBiome biome) {
        return ResourceKey.create(Registries.BIOME, CityItems.id(biome.id));
    }

    static Realm realm(ServerLevel level) {
        return level.dimension() == Level.OVERWORLD ? Realm.OVERWORLD : level.dimension() == Level.NETHER ? Realm.NETHER : level.dimension() == Level.END ? Realm.END : null;
    }

    /** Puts the biomes of cities where they are, on top of the ones the land would have. */
    public static NoiseBiomeResolver settle(Keeper keeper, NoiseBiomeResolver land, ChunkPos pos) {
        Cities cities = keeper.abandonedcities$get();
        CityBiome.Chooser chooser = cities == null || cities.world == null ? null : cities.world.biomes(pos.x(), pos.z());
        return chooser == null ? land : (x, y, z) -> {
            CityBiome own = chooser.at(QuartPos.toBlock(x), QuartPos.toBlock(y), QuartPos.toBlock(z));
            return own == null ? land.getNoiseBiome(x, y, z) : cities.biomes.get(own);
        };
    }
}
