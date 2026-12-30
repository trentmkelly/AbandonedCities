package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.builder.WorldBuilder;
import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityPlan;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;

/** The cities of one dimension. */
public final class CityWorld {

    /** Implemented by {@link RandomState} through a mixin. */
    public interface Holder {

        CityWorld abandonedcities$get();

        void abandonedcities$set(CityWorld cities);
    }

    /** Stands for "looked at this dimension, and it cannot have cities". */
    private static final CityWorld NONE = new CityWorld(0, null, null);
    /** How far a village would have to stay from the outskirts, in blocks. */
    private static final int ELBOW_ROOM = 80;

    private final long seed;
    private final Planner planner;
    private final WorldBuilder builder;

    private CityWorld(long seed, Planner planner, WorldBuilder builder) {
        this.seed = seed;
        this.planner = planner;
        this.builder = builder;
    }

    /** Null if this dimension has no cities. */
    public static CityWorld of(ServerLevel level) {
        RandomState random = level.getChunkSource().randomState();
        Holder holder = (Holder) (Object) random;
        CityWorld cities = holder.abandonedcities$get();
        if (cities == null) {
            synchronized (random) {
                cities = holder.abandonedcities$get();
                if (cities == null) {
                    cities = create(level, random);
                    holder.abandonedcities$set(cities);
                }
            }
        }
        return cities == NONE ? null : cities;
    }

    /** Like {@link #of}, for places that do not know the level. Null too if {@link #of} was never asked. */
    public static CityWorld known(RandomState random) {
        CityWorld cities = ((Holder) (Object) random).abandonedcities$get();
        return cities == NONE ? null : cities;
    }

    private static CityWorld create(ServerLevel level, RandomState random) {
        if (level.dimension() != Level.OVERWORLD
                || !(level.getChunkSource().getGenerator() instanceof NoiseBasedChunkGenerator generator)) {
            return NONE;
        }
        VanillaTerrain terrain = new VanillaTerrain(random, generator.generatorSettings().value());
        if (!terrain.isUsable()) {
            AbandonedCities.LOG.warn("This world's terrain cannot be planned ahead, so it will have no cities");
            return NONE;
        }
        WorldOptions options = SavedOptions.load(level.getServer());
        Planner planner = new Planner(level.getSeed(), terrain, options, Catalog.builtIn());
        return new CityWorld(level.getSeed(), planner, new WorldBuilder(level.getSeed(), planner, terrain.seaLevel()));
    }

    public Planner planner() {
        return planner;
    }

    /** @param ruined  false for cities as they were before their end */
    public void build(ChunkAccess chunk, boolean ruined) {
        ChunkPos pos = chunk.getPos();
        try {
            builder.build(() -> new ChunkCanvas(chunk, seed), pos.getMinBlockX(), pos.getMinBlockZ(), !ruined);
        } catch (RuntimeException e) {
            // Vanilla reports a failed chunk without saying what we were doing
            throw new IllegalStateException("Could not build the city at chunk " + pos, e);
        }
    }

    /** True if a city, or the land right around it, covers this chunk. */
    public boolean isBuiltUp(ChunkPos pos) {
        int x = pos.getMinBlockX() + 8;
        int z = pos.getMinBlockZ() + 8;
        for (City city : planner.citiesTouching(x - ELBOW_ROOM, z - ELBOW_ROOM, x + ELBOW_ROOM, z + ELBOW_ROOM)) {
            CityPlan plan = planner.plan(city);
            for (int dx = -ELBOW_ROOM; dx <= ELBOW_ROOM; dx += CityPlan.CELL) {
                for (int dz = -ELBOW_ROOM; dz <= ELBOW_ROOM; dz += CityPlan.CELL) {
                    if (plan.contains(x + dx, z + dz)) {
                        return true;
                    }
                }
            }
        }
        return false;
    }
}
