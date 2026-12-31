package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.builder.BrokenSite;
import io.github.trentmkelly.abandonedcities.builder.HiddenSite;
import io.github.trentmkelly.abandonedcities.builder.Mood;
import io.github.trentmkelly.abandonedcities.builder.WorldBuilder;
import io.github.trentmkelly.abandonedcities.planner.BrokenCity;
import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.Cavern;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityPlan;
import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.planner.NetherTerrain;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.SunkenCity;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import io.github.trentmkelly.abandonedcities.platform.Platform;
import net.minecraft.world.level.biome.NoiseBiomeResolver;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.RandomState;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

/** The cities of one dimension. */
public final class CityWorld {

    /** Implemented by {@link RandomState} through a mixin. */
    public interface Keeper {

        CityWorld abandonedcities$get();

        void abandonedcities$set(CityWorld cities);
    }

    /** Stands for "looked at this dimension, and it cannot have cities". */
    private static final CityWorld NONE = new CityWorld(0, null, null, null, null, null, null);
    private static final ResourceKey<Biome> INFERNAL_CITY = ResourceKey.create(Registries.BIOME,
            Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "infernal_city"));
    private static final ResourceKey<Biome> SUNKEN_CITY = ResourceKey.create(Registries.BIOME,
            Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "sunken_city"));
    private static final ResourceKey<Biome> HIDDEN_CITY = ResourceKey.create(Registries.BIOME,
            Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "hidden_city"));
    private static final ResourceKey<Biome> HIDDEN_CITY_DARK = ResourceKey.create(Registries.BIOME,
            Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "hidden_city_dark"));
    private static final ResourceKey<Biome> BROKEN_CITY = ResourceKey.create(Registries.BIOME,
            Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "broken_city"));
    /** Where a city of the End is whole. Endermen are different there. */
    public static final ResourceKey<Biome> MENDED_CITY = ResourceKey.create(Registries.BIOME,
            Identifier.fromNamespaceAndPath(AbandonedCities.MOD_ID, "mended_city"));
    /** How open a cavern has to be to belong to the biome of its city, so that its rim is still that of the land around. */
    private static final double SETTLED = 0.35;
    /** Width of the outer slope of a sunken city that still belongs to the sea around it. */
    private static final int SHORE = 40;
    /** How far a village would have to stay from the outskirts, in blocks. */
    private static final int ELBOW_ROOM = 80;
    /** The same in the Nether, where fortresses sprawl much further. */
    private static final int NETHER_ELBOW_ROOM = 176;

    /** The same for the game's own end cities, which grow in any direction. */
    private static final int END_ELBOW_ROOM = 144;
    /** Distance from the middle to where the biome of a city in the End begins. */
    private static final int OUTER_ISLANDS = 304;

    /** How far a lake must stay away, which includes its own size. */
    private static final int LAKE = 32;

    private final long seed;
    private final Planner planner;
    private final WorldBuilder builder;
    /** What cities of the Nether and the End are in biome maps, or what sunken ones are in the Overworld. The others leave the land's own biomes alone. */
    private final Holder<Biome> biome;
    /** The biomes of hidden cities, with and without their sun, or in the End the one of cities that are whole. Null in the Nether. */
    private final Holder<Biome> lit;
    private final Holder<Biome> dark;
    private final Supplier<SavedOptions.Settings> rules;

    private CityWorld(long seed, Planner planner, WorldBuilder builder, Holder<Biome> biome, Holder<Biome> lit, Holder<Biome> dark, Supplier<SavedOptions.Settings> rules) {
        this.seed = seed;
        this.planner = planner;
        this.builder = builder;
        this.biome = biome;
        this.lit = lit;
        this.dark = dark;
        this.rules = rules;
    }

    /** Null if this dimension has no cities. */
    public static CityWorld of(ServerLevel level) {
        RandomState random = level.getChunkSource().randomState();
        Keeper keeper = Platform.INSTANCE.keeper(level, random);
        if (keeper == null) {
            return null;
        }
        CityWorld cities = keeper.abandonedcities$get();
        if (cities == null) {
            synchronized (random) {
                cities = keeper.abandonedcities$get();
                if (cities == null) {
                    cities = create(level, random);
                    keeper.abandonedcities$set(cities);
                }
            }
        }
        return cities == NONE ? null : cities;
    }

    /** Like {@link #of}, for places that do not know the level. Null too if {@link #of} was never asked. */
    public static CityWorld known(RandomState random) {
        CityWorld cities = ((Keeper) (Object) random).abandonedcities$get();
        return cities == NONE ? null : cities;
    }

    private static CityWorld create(ServerLevel level, RandomState random) {
        if (!(Platform.INSTANCE.terrainGenerator(level) instanceof NoiseBasedChunkGenerator generator)) {
            return NONE;
        }
        NoiseGeneratorSettings settings = generator.generatorSettings().value();
        if (level.dimension() == Level.NETHER) {
            return createNether(level, settings);
        }
        if (level.dimension() == Level.END) {
            return createEnd(level, random, settings);
        }
        if (level.dimension() != Level.OVERWORLD) {
            return NONE;
        }
        VanillaTerrain terrain = new VanillaTerrain(random, settings);
        if (!terrain.isUsable()) {
            AbandonedCities.LOG.warn("This world's terrain cannot be planned ahead, so it will have no cities");
            return NONE;
        }
        WorldOptions options = SavedOptions.load(level, Realm.OVERWORLD);
        Planner planner = new Planner(level.getSeed(), terrain, options, Catalog.builtIn());
        return new CityWorld(level.getSeed(), planner, new WorldBuilder(level.getSeed(), planner, terrain.seaLevel()),
                level.registryAccess().lookupOrThrow(Registries.BIOME).getOrThrow(SUNKEN_CITY), level.registryAccess().lookupOrThrow(Registries.BIOME).getOrThrow(HIDDEN_CITY),
                level.registryAccess().lookupOrThrow(Registries.BIOME).getOrThrow(HIDDEN_CITY_DARK), () -> Platform.INSTANCE.settings(level));
    }

    private static CityWorld createNether(ServerLevel level, NoiseGeneratorSettings settings) {
        WorldOptions options = SavedOptions.load(level, Realm.NETHER);
        if (options == null) {
            return NONE;
        }
        if (settings.seaLevel() != NetherTerrain.SEA || settings.noiseSettings().minY() != 0 || settings.noiseSettings().height() != 128) {
            AbandonedCities.LOG.warn("The Nether has an unusual height in this world, so it will have no cities");
            return NONE;
        }
        Planner planner = new Planner(level.getSeed(), new NetherTerrain(level.getSeed()), options, Catalog.of(Realm.NETHER));
        return new CityWorld(level.getSeed(), planner, new WorldBuilder(level.getSeed(), planner, NetherTerrain.SEA),
                level.registryAccess().lookupOrThrow(Registries.BIOME).getOrThrow(INFERNAL_CITY), null, null, () -> Platform.INSTANCE.settings(level));
    }

    private static CityWorld createEnd(ServerLevel level, RandomState random, NoiseGeneratorSettings settings) {
        WorldOptions options = SavedOptions.load(level, Realm.END);
        if (options == null) {
            return NONE;
        }
        if (!VanillaIslands.fits(settings)) {
            AbandonedCities.LOG.warn("The End has an unusual height in this world, so it will have no cities");
            return NONE;
        }
        Planner planner = new Planner(level.getSeed(), new VanillaIslands(random, settings), options, Catalog.of(Realm.END));
        return new CityWorld(level.getSeed(), planner, new WorldBuilder(level.getSeed(), planner, 0), level.registryAccess().lookupOrThrow(Registries.BIOME).getOrThrow(BROKEN_CITY),
                level.registryAccess().lookupOrThrow(Registries.BIOME).getOrThrow(MENDED_CITY), null, () -> Platform.INSTANCE.settings(level));
    }

    public Realm realm() {
        return planner.realm();
    }

    /** Whether the game may still build villages of its own. */
    public boolean allowsVillages() {
        return rules.get().vanillaVillages();
    }

    /** Whether the game may still build end cities of its own. */
    public boolean allowsEndCities() {
        return rules.get().vanillaEndCities();
    }

    /** Puts the biome of cities where they are, on top of the ones the land would have. */
    public NoiseBiomeResolver settle(NoiseBiomeResolver biomes, ChunkPos pos) {
        int x = pos.getMinBlockX();
        int z = pos.getMinBlockZ();
        if (realm() == Realm.OVERWORLD) {
            List<SunkenCity> sunken = planner.sunkenTouching(x, z, x + 15, z + 15);
            List<HiddenCity> hidden = planner.hiddenTouching(x, z, x + 15, z + 15);
            if (!hidden.isEmpty()) {
                return settle(biomes, hidden.getFirst());
            }
            return sunken.isEmpty() ? biomes : (quartX, quartY, quartZ) -> sunken.stream().anyMatch(city ->
                    Math.hypot(QuartPos.toBlock(quartX) + 2 - city.x(), QuartPos.toBlock(quartZ) + 2 - city.z()) < SunkenCity.REACH - SHORE)
                    ? biome : biomes.getNoiseBiome(quartX, quartY, quartZ);
        }
        if (realm() == Realm.END) {
            List<BrokenCity> broken = planner.brokenTouching(x, z, x + 15, z + 15);
            Holder<Biome> own = mood().intact() ? lit : biome;
            return broken.isEmpty() ? biomes : (quartX, quartY, quartZ) -> broken.stream().anyMatch(city ->
                    Math.hypot(QuartPos.toBlock(quartX) + 2 - city.x(), QuartPos.toBlock(quartZ) + 2 - city.z()) < OUTER_ISLANDS)
                    ? own : biomes.getNoiseBiome(quartX, quartY, quartZ);
        }
        List<City> near = planner.citiesTouching(x, z, x + 15, z + 15);
        if (near.isEmpty()) {
            return biomes;
        }
        List<Cavern> caverns = near.stream().map(planner::cavern).toList();
        return (quartX, quartY, quartZ) -> {
            double middleX = QuartPos.toBlock(quartX) + 2;
            double middleZ = QuartPos.toBlock(quartZ) + 2;
            return caverns.stream().anyMatch(cavern -> cavern.openness(middleX, middleZ) > SETTLED) ? biome : biomes.getNoiseBiome(quartX, quartY, quartZ);
        };
    }

    /** Only the cavern itself is a biome of its own. Above it, the land goes on as if nothing were there. */
    private NoiseBiomeResolver settle(NoiseBiomeResolver biomes, HiddenCity city) {
        HiddenSite site = site(city);
        return (quartX, quartY, quartZ) -> {
            int x = QuartPos.toBlock(quartX) + 2;
            int y = QuartPos.toBlock(quartY) + 2;
            int z = QuartPos.toBlock(quartZ) + 2;
            return y < HiddenCity.ROOF && y > HiddenSite.BOTTOM && site.contains(x, Math.max(y, HiddenSite.LAKE), z) ? site.isLit(site.districtAt(x, z)) ? lit : dark
                    : biomes.getNoiseBiome(quartX, quartY, quartZ);
        };
    }

    public Planner planner() {
        return planner;
    }

    private Mood mood() {
        SavedOptions.Settings settings = rules.get();
        return new Mood(!settings.ruinedCities(), settings.hiddenCitiesJustLeft());
    }

    /** The hidden city whose cavern is at or below this place, or null. */
    public HiddenCity hiddenAt(BlockPos pos) {
        return planner.hiddenTouching(pos.getX(), pos.getZ(), pos.getX(), pos.getZ()).stream().findFirst().orElse(null);
    }

    public HiddenSite site(HiddenCity city) {
        return builder.hidden(city, mood());
    }

    /** The city of the End around this place, or null. */
    public BrokenCity brokenAt(int x, int z) {
        return planner.brokenTouching(x, z, x, z).stream().findFirst().orElse(null);
    }

    public BrokenSite site(BrokenCity city) {
        return builder.broken(city);
    }

    /** What the biome of a hidden city becomes where its light returns. */
    public Holder<Biome> litBiome() {
        return lit;
    }

    /** What this biome becomes where a city of the End is whole again. */
    public Holder<Biome> mended(Holder<Biome> biome) {
        return biome.is(BROKEN_CITY) ? lit : biome;
    }

    public void build(ServerLevel level, ChunkAccess chunk) {
        ChunkPos pos = chunk.getPos();
        try {
            ChunkCanvas[] canvas = new ChunkCanvas[1];
            builder.build(() -> canvas[0] = new ChunkCanvas(chunk, seed), pos.getMinBlockX(), pos.getMinBlockZ(), mood());
            if (canvas[0] != null) {
                canvas[0].settle(level);
            }
        } catch (RuntimeException e) {
            // The game may wait for this chunk for ever before it reports anything, so say it now
            AbandonedCities.LOG.error("Could not build the city at chunk {}", pos, e);
            throw new IllegalStateException("Could not build the city at chunk " + pos, e);
        }
    }

    /** Same exclusion distances and stronghold exception on all platforms. */
    public boolean excludes(ChunkPos pos, boolean surface, boolean stronghold, boolean village, boolean endCity) {
        surface |= realm() == Realm.NETHER;
        return surface && ((!allowsVillages() && village)
                || realm() == Realm.END && (isAmongIslands(pos) || !allowsEndCities() && endCity)
                || isBuiltUp(pos))
                || !stronghold && (isSunken(pos) || !surface && isAboveHidden(pos));
    }

    /** True if a city or town, or the land right around it, covers this chunk. */
    public boolean isBuiltUp(ChunkPos pos) {
        return isCityWithin(pos.getMinBlockX() + 8, pos.getMinBlockZ() + 8, realm() == Realm.NETHER ? NETHER_ELBOW_ROOM : ELBOW_ROOM);
    }

    /** True if something the size of an end city could reach from here into a city of the End. */
    public boolean isAmongIslands(ChunkPos pos) {
        int x = pos.getMinBlockX() + 8;
        int z = pos.getMinBlockZ() + 8;
        return !planner.brokenTouching(x - END_ELBOW_ROOM, z - END_ELBOW_ROOM, x + END_ELBOW_ROOM, z + END_ELBOW_ROOM).isEmpty();
    }

    /** True if a sunken city, or whatever could reach into it from here, covers this chunk. */
    public boolean isSunken(ChunkPos pos) {
        int x = pos.getMinBlockX() + 8;
        int z = pos.getMinBlockZ() + 8;
        return !planner.sunkenTouching(x - ELBOW_ROOM, z - ELBOW_ROOM, x + ELBOW_ROOM, z + ELBOW_ROOM).isEmpty();
    }

    /** True if something that sprawls underground could reach from here into a hidden city. */
    public boolean isAboveHidden(ChunkPos pos) {
        int x = pos.getMinBlockX() + 8;
        int z = pos.getMinBlockZ() + 8;
        return !planner.hiddenTouching(x - NETHER_ELBOW_ROOM / 2, z - NETHER_ELBOW_ROOM / 2, x + NETHER_ELBOW_ROOM / 2, z + NETHER_ELBOW_ROOM / 2).isEmpty();
    }

    /** True if something the size of a lake would cut into a city, a town or a road here. */
    public boolean isInTheWay(BlockPos pos) {
        return isBesideHidden(pos) || isCityWithin(pos.getX(), pos.getZ(), LAKE) || planner.isRoadWithin(pos.getX(), pos.getZ(), LAKE);
    }

    /** True if something the size of a lake would cut into a hidden city here, or into the way to one. */
    public boolean isBesideHidden(BlockPos pos) {
        return pos.getY() < HiddenCity.ROOF + LAKE / 2 && !planner.hiddenTouching(pos.getX() - LAKE, pos.getZ() - LAKE, pos.getX() + LAKE, pos.getZ() + LAKE).isEmpty()
                || builder.isBesideHiddenLine(pos.getX(), pos.getY(), pos.getZ(), LAKE, mood());
    }

    private boolean isCityWithin(int x, int z, int room) {
        List<CityPlan> plans = new ArrayList<>();
        planner.citiesTouching(x - room, z - room, x + room, z + room).forEach(city -> plans.add(planner.plan(city)));
        planner.townsTouching(x - room, z - room, x + room, z + room).forEach(town -> plans.add(planner.plan(town)));
        for (CityPlan plan : plans) {
            for (int dx = -room; dx <= room; dx += CityPlan.CELL) {
                for (int dz = -room; dz <= room; dz += CityPlan.CELL) {
                    if (plan.contains(x + dx, z + dz)) {
                        return true;
                    }
                }
            }
        }
        return false;
    }
}
