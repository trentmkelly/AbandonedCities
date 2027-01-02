package io.github.trentmkelly.abandonedcities.paper;

import io.github.trentmkelly.abandonedcities.planner.Memo;
import io.github.trentmkelly.abandonedcities.vanilla.Cities;
import io.github.trentmkelly.abandonedcities.vanilla.ServerWorld;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.core.QuartPos;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.biome.NoiseBiomeResolver;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import org.bukkit.Registry;
import org.bukkit.World;
import org.bukkit.block.Biome;
import org.bukkit.craftbukkit.CraftWorld;
import org.bukkit.craftbukkit.block.CraftBiome;
import org.bukkit.craftbukkit.generator.CraftChunkData;
import org.bukkit.craftbukkit.generator.CustomChunkGenerator;
import org.bukkit.generator.BiomeProvider;
import org.bukkit.generator.BlockPopulator;
import org.bukkit.generator.ChunkGenerator;
import org.bukkit.generator.WorldInfo;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** One instance per world. The callback owns the chunk only until it returns. */
final class CityGenerator extends ChunkGenerator implements Cities.Keeper {
    private volatile Cities cities;
    private volatile boolean filteredDecorations;

    @Override
    public Cities abandonedcities$get() {
        return cities;
    }

    @Override
    public void abandonedcities$set(Cities cities) {
        this.cities = cities;
    }

    @Override public boolean shouldGenerateNoise() { return true; }
    @Override public boolean shouldGenerateSurface() { return true; }
    @Override public boolean shouldGenerateBedrock() { return true; }
    @Override public boolean shouldGenerateCaves() { return true; }
    @Override public boolean shouldGenerateDecorations() { return !filteredDecorations; }
    @Override public boolean shouldGenerateMobs() { return true; }
    @Override public boolean shouldGenerateStructures() { return true; }

    @Override
    public List<BlockPopulator> getDefaultPopulators(World world) {
        var generator = ((CraftWorld) world).getHandle().getChunkSource().getGenerator();
        if (world.getEnvironment() == World.Environment.NORMAL && generator instanceof CustomChunkGenerator wrapper
                && wrapper.getDelegate() instanceof NoiseBasedChunkGenerator terrain) {
            var populator = new CityDecorations(terrain).populator();
            filteredDecorations = true;
            return List.of(populator);
        }
        return List.of();
    }

    // Last hook in Paper's terrain pass, before decorations and lighting.
    @Override
    public void generateCaves(WorldInfo world, Random random, int x, int z, ChunkData data) {
        var level = ((CraftWorld) world).getHandle();
        CityWorld plan = Cities.of(level);
        if (plan != null) {
            plan.build(ServerWorld.of(level).raw(((CraftChunkData) data).getHandle()));
        }
    }

    @Override
    public BiomeProvider getDefaultBiomeProvider(WorldInfo info) {
        BiomeProvider vanilla = info.vanillaBiomeProvider();
        return new BiomeProvider() {
            // Each resolver answers all the biome samples in one chunk. Never load nearby chunks.
            private final Memo<ChunkPos, NoiseBiomeResolver> recent = new Memo<>(1024);
            private final NoiseBiomeResolver land = (x, y, z) -> CraftBiome.bukkitToMinecraftHolder(
                    vanilla.getBiome(info, QuartPos.toBlock(x), QuartPos.toBlock(y), QuartPos.toBlock(z)));

            @Override
            public Biome getBiome(WorldInfo world, int x, int y, int z) {
                if (!(world instanceof CraftWorld current) || cities == null) {
                    return vanilla.getBiome(info, x, y, z);
                }
                if (Cities.of(current.getHandle()) == null) {
                    return vanilla.getBiome(info, x, y, z);
                }
                var pos = new ChunkPos(x >> 4, z >> 4);
                var resolver = recent.get(pos, () -> Cities.settle(CityGenerator.this, land, pos));
                return CraftBiome.minecraftHolderToBukkit(resolver.getNoiseBiome(x >> 2, y >> 2, z >> 2));
            }

            @Override
            public List<Biome> getBiomes(WorldInfo world) {
                var result = new ArrayList<>(vanilla.getBiomes(info));
                for (Biome biome : Registry.BIOME) {
                    if (!biome.getKey().getNamespace().equals("abandonedcities")) {
                        continue;
                    }
                    boolean possible = switch (biome.getKey().getKey()) {
                        case "infernal_city" -> info.getEnvironment() == World.Environment.NETHER;
                        case "hidden_city", "hidden_city_dark", "sunken_city" -> info.getEnvironment() == World.Environment.NORMAL;
                        case "broken_city", "mended_city" -> info.getEnvironment() == World.Environment.THE_END;
                        default -> false;
                    };
                    if (possible) {
                        result.add(biome);
                    }
                }
                return result;
            }
        };
    }
}
