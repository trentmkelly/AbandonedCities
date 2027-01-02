package io.github.trentmkelly.abandonedcities.worldgen;

import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.builder.BrokenSite;
import io.github.trentmkelly.abandonedcities.builder.HiddenSite;
import io.github.trentmkelly.abandonedcities.builder.Mood;
import io.github.trentmkelly.abandonedcities.builder.WorldBuilder;
import io.github.trentmkelly.abandonedcities.game.CityBiome;
import io.github.trentmkelly.abandonedcities.game.RawChunk;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.planner.BrokenCity;
import io.github.trentmkelly.abandonedcities.planner.Catalog;
import io.github.trentmkelly.abandonedcities.planner.Cavern;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityPlan;
import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.planner.Islands;
import io.github.trentmkelly.abandonedcities.planner.NetherTerrain;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.planner.Realm;
import io.github.trentmkelly.abandonedcities.planner.SunkenCity;
import io.github.trentmkelly.abandonedcities.planner.Terrain;
import io.github.trentmkelly.abandonedcities.planner.WorldOptions;

import java.util.ArrayList;
import java.util.List;
import java.util.function.ToIntFunction;

/** The cities of one dimension. Everything here can be asked from any thread. */
public final class CityWorld {

    /** Size of the cells that biomes are made of. */
    private static final int QUART = 4;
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
    private final ToIntFunction<Rule> rules;

    private CityWorld(long seed, Planner planner, int sea, ToIntFunction<Rule> rules) {
        this.seed = seed;
        this.planner = planner;
        this.builder = new WorldBuilder(seed, planner, sea);
        this.rules = rules;
    }

    /** Null if this world cannot have cities, or is not supposed to. */
    public static CityWorld overworld(World world, NoiseTerrain terrain) {
        if (!terrain.isUsable()) {
            AbandonedCities.LOG.warn("This world's terrain cannot be planned ahead, so it will have no cities");
            return null;
        }
        return create(world, Realm.OVERWORLD, terrain, terrain.seaLevel());
    }

    /**
     * The same for the Nether.
     *
     * @param sea  height of the lava
     */
    public static CityWorld nether(World world, int sea, int minY, int height) {
        if (sea != NetherTerrain.SEA || minY != 0 || height != 128) {
            AbandonedCities.LOG.warn("The Nether has an unusual height in this world, so it will have no cities");
            return null;
        }
        return create(world, Realm.NETHER, new NetherTerrain(world.seed()), NetherTerrain.SEA);
    }

    /** The same for the End. */
    public static CityWorld end(World world, Islands islands, int minY, int height) {
        if (minY != 0 || height != (Islands.LAYERS - 1) * Islands.RISE) {
            AbandonedCities.LOG.warn("The End has an unusual height in this world, so it will have no cities");
            return null;
        }
        return create(world, Realm.END, islands, 0);
    }

    private static CityWorld create(World world, Realm realm, Terrain terrain, int sea) {
        WorldOptions options = SavedOptions.load(world.folder(), world::setting, realm);
        return options == null ? null : new CityWorld(world.seed(), new Planner(world.seed(), terrain, options, Catalog.of(realm)), sea, world::setting);
    }

    public Realm realm() {
        return planner.realm();
    }

    /** Whether the game may still build villages of its own. */
    public boolean allowsVillages() {
        return is(Rule.VANILLA_VILLAGES);
    }

    /** Whether the game may still build end cities of its own. */
    public boolean allowsEndCities() {
        return is(Rule.VANILLA_END_CITIES);
    }

    private boolean is(Rule rule) {
        return rules.applyAsInt(rule) != 0;
    }

    /** The biomes of cities in this chunk, for the lowest corner of each cell of 4 by 4 by 4 blocks. Null if there are none, so that the land keeps its own. */
    public CityBiome.Chooser biomes(int chunkX, int chunkZ) {
        int x = chunkX << 4;
        int z = chunkZ << 4;
        if (realm() == Realm.OVERWORLD) {
            List<HiddenCity> hidden = planner.hiddenTouching(x, z, x + 15, z + 15);
            if (!hidden.isEmpty()) {
                return biomes(hidden.get(0));
            }
            List<SunkenCity> sunken = planner.sunkenTouching(x, z, x + 15, z + 15);
            return sunken.isEmpty() ? null : (atX, atY, atZ) -> sunken.stream().anyMatch(city ->
                    Math.hypot(atX + QUART / 2 - city.x(), atZ + QUART / 2 - city.z()) < SunkenCity.REACH - SHORE) ? CityBiome.SUNKEN : null;
        }
        if (realm() == Realm.END) {
            List<BrokenCity> broken = planner.brokenTouching(x, z, x + 15, z + 15);
            CityBiome own = mood().intact() ? CityBiome.MENDED : CityBiome.BROKEN;
            return broken.isEmpty() ? null : (atX, atY, atZ) -> broken.stream().anyMatch(city ->
                    Math.hypot(atX + QUART / 2 - city.x(), atZ + QUART / 2 - city.z()) < OUTER_ISLANDS) ? own : null;
        }
        List<Cavern> caverns = planner.citiesTouching(x, z, x + 15, z + 15).stream().map(planner::cavern).toList();
        return caverns.isEmpty() ? null : (atX, atY, atZ) ->
                caverns.stream().anyMatch(cavern -> cavern.openness(atX + QUART / 2, atZ + QUART / 2) > SETTLED) ? CityBiome.INFERNAL : null;
    }

    /** Only the cavern itself is a biome of its own. Above it, the land goes on as if nothing were there. */
    private CityBiome.Chooser biomes(HiddenCity city) {
        HiddenSite site = site(city);
        return (atX, atY, atZ) -> {
            int x = atX + QUART / 2;
            int y = atY + QUART / 2;
            int z = atZ + QUART / 2;
            return y < HiddenCity.ROOF && y > HiddenSite.BOTTOM && site.contains(x, Math.max(y, HiddenSite.LAKE), z)
                    ? site.isLit(site.districtAt(x, z)) ? CityBiome.HIDDEN : CityBiome.HIDDEN_DARK : null;
        };
    }

    public Planner planner() {
        return planner;
    }

    public Mood mood() {
        return new Mood(rules.applyAsInt(Rule.DAMAGE), is(Rule.HIDDEN_CITIES_JUST_LEFT));
    }

    /** The hidden city whose cavern is at or below this place, or null. */
    public HiddenCity hiddenAt(int x, int z) {
        return planner.hiddenTouching(x, z, x, z).stream().findFirst().orElse(null);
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

    /** Builds whatever there is in a chunk that only has terrain so far. */
    public void build(RawChunk chunk) {
        try {
            ChunkCanvas[] canvas = new ChunkCanvas[1];
            builder.build(() -> canvas[0] = new ChunkCanvas(chunk, seed), chunk.chunkX() << 4, chunk.chunkZ() << 4, mood(), rules.applyAsInt(Rule.SPAWNERS));
            if (canvas[0] != null) {
                canvas[0].settle();
            }
        } catch (RuntimeException e) {
            // The game may wait for this chunk for ever before it reports anything, so say it now
            AbandonedCities.LOG.error("Could not build the city at chunk {}, {}", chunk.chunkX(), chunk.chunkZ(), e);
            throw new IllegalStateException("Could not build the city at chunk " + chunk.chunkX() + ", " + chunk.chunkZ(), e);
        }
    }

    /**
     * Whether something that the game itself wants to build in this chunk has to go. Nothing may land on top of a city. Whatever is underground
     * may stay, except in the Nether, where everything is, and close to a sunken or hidden city, which only strongholds may cross.
     *
     * @param surface     whether it, or anything like it, stands on the ground
     * @param stronghold  whether it can only be a stronghold
     */
    public boolean excludes(int chunkX, int chunkZ, boolean surface, boolean stronghold, boolean village, boolean endCity) {
        surface |= realm() == Realm.NETHER;
        return surface && ((!allowsVillages() && village)
                || realm() == Realm.END && (isAmongIslands(chunkX, chunkZ) || !allowsEndCities() && endCity)
                || isBuiltUp(chunkX, chunkZ) || isGreatSite(chunkX, chunkZ))
                || !stronghold && (isSunken(chunkX, chunkZ) || !surface && isAboveHidden(chunkX, chunkZ));
    }

    /** True if a city or town, or the land right around it, covers this chunk. */
    private boolean isBuiltUp(int chunkX, int chunkZ) {
        return isCityWithin((chunkX << 4) + 8, (chunkZ << 4) + 8, realm() == Realm.NETHER ? NETHER_ELBOW_ROOM : ELBOW_ROOM);
    }

    /** True if something that stands on the ground here could reach into one of the great sites. */
    private boolean isGreatSite(int chunkX, int chunkZ) {
        int x = (chunkX << 4) + 8;
        int z = (chunkZ << 4) + 8;
        return !planner.sitesTouching(x - ELBOW_ROOM, z - ELBOW_ROOM, x + ELBOW_ROOM, z + ELBOW_ROOM).isEmpty();
    }

    /** True if something the size of an end city could reach from here into a city of the End. */
    private boolean isAmongIslands(int chunkX, int chunkZ) {
        int x = (chunkX << 4) + 8;
        int z = (chunkZ << 4) + 8;
        return !planner.brokenTouching(x - END_ELBOW_ROOM, z - END_ELBOW_ROOM, x + END_ELBOW_ROOM, z + END_ELBOW_ROOM).isEmpty();
    }

    /** True if a sunken city, or whatever could reach into it from here, covers this chunk. */
    private boolean isSunken(int chunkX, int chunkZ) {
        int x = (chunkX << 4) + 8;
        int z = (chunkZ << 4) + 8;
        return !planner.sunkenTouching(x - ELBOW_ROOM, z - ELBOW_ROOM, x + ELBOW_ROOM, z + ELBOW_ROOM).isEmpty();
    }

    /** True if something that sprawls underground could reach from here into a hidden city. */
    private boolean isAboveHidden(int chunkX, int chunkZ) {
        int x = (chunkX << 4) + 8;
        int z = (chunkZ << 4) + 8;
        return !planner.hiddenTouching(x - NETHER_ELBOW_ROOM / 2, z - NETHER_ELBOW_ROOM / 2, x + NETHER_ELBOW_ROOM / 2, z + NETHER_ELBOW_ROOM / 2).isEmpty();
    }

    /** True if something the size of a lake would cut into a city, a town or a road here. */
    public boolean isInTheWay(int x, int y, int z) {
        return isBesideHidden(x, y, z) || !planner.sitesTouching(x - LAKE, z - LAKE, x + LAKE, z + LAKE).isEmpty() || isCityWithin(x, z, LAKE) || planner.isRoadWithin(x, z, LAKE);
    }

    /** True if something the size of a lake would cut into a hidden city here, or into the way to one. */
    public boolean isBesideHidden(int x, int y, int z) {
        return y < HiddenCity.ROOF + LAKE / 2 && !planner.hiddenTouching(x - LAKE, z - LAKE, x + LAKE, z + LAKE).isEmpty()
                || builder.isBesideHiddenLine(x, y, z, LAKE, mood());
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
