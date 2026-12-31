package io.github.trentmkelly.abandonedcities.sun;

import io.github.trentmkelly.abandonedcities.builder.HiddenSite;
import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.platform.Platform;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CopperBulbBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.AABB;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.Iterator;
import java.util.List;

/**
 * Lets players repair the sun of a hidden city. Light comes back to one district at a time and spreads outwards from the middle. Chunks that
 * nobody is near wait until somebody is.
 */
public final class Suns {

    /** Ticks between two chunks that light up. */
    private static final int PACE = 3;
    /** Nothing below the lowest of these layers belongs to a cavern, and nothing above the highest. */
    static final int BOTTOM = -56;
    static final int TOP = HiddenCity.ROOF;
    private static final int BURNS = 160;
    /** Changes blocks without asking their neighbours what they think of it, since there are thousands. */
    private static final int QUIETLY = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;

    private Suns() {
    }

    /** Somebody put a crystal into this socket. False if nothing comes of it. */
    public static boolean accept(ServerLevel level, BlockPos pos) {
        CityWorld cities = CityWorld.of(level);
        HiddenCity city = cities == null || !Platform.INSTANCE.settings(level).repairableSun() ? null : cities.hiddenAt(pos);
        if (city == null) {
            return false;
        }
        HiddenSite site = cities.site(city);
        int number = site.socketAt(pos.getX(), pos.getY(), pos.getZ());
        if (number < 0) {
            return false;
        }
        SunState state = level.getDataStorage().computeIfAbsent(SunState.TYPE);
        if (number < HiddenSite.DISTRICTS) {
            light(level, state, city, site, number);
        } else {
            state.surges.add(new SunState.Surge(city.x(), city.z(), Surges.LASTS));
            level.playSound(null, city.x(), HiddenSite.SUN, city.z(), SoundEvents.END_PORTAL_SPAWN, SoundSource.BLOCKS, 12, 0.5F);
        }
        state.setDirty();
        return true;
    }

    private static void light(ServerLevel level, SunState state, HiddenCity city, HiddenSite site, int district) {
        List<SunState.Wait> chunks = new ArrayList<>();
        for (int cx = city.x() - HiddenCity.REACH >> 4; cx <= city.x() + HiddenCity.REACH >> 4; cx++) {
            for (int cz = city.z() - HiddenCity.REACH >> 4; cz <= city.z() + HiddenCity.REACH >> 4; cz++) {
                for (int i = 0; i < 256; i += 5) {
                    if (site.districtAt((cx << 4) + i % 16, (cz << 4) + i / 16) == district) {
                        chunks.add(new SunState.Wait(city.x(), city.z(), district, cx, cz));
                        break;
                    }
                }
            }
        }
        chunks.sort(Comparator.comparingDouble(chunk -> Math.hypot((chunk.chunkX() << 4) + 8 - city.x(), (chunk.chunkZ() << 4) + 8 - city.z())));
        state.waiting.addAll(chunks);
        level.playSound(null, city.x(), HiddenSite.SUN, city.z(), SoundEvents.BEACON_ACTIVATE, SoundSource.BLOCKS, 12, 0.6F);
        level.playSound(null, city.x(), HiddenSite.SUN, city.z(), SoundEvents.IRON_DOOR_OPEN, SoundSource.BLOCKS, 12, 0.5F);
    }

    /** Once every tick for each dimension. */
    public static void tick(ServerLevel level) {
        SunState state = level.getDataStorage().get(SunState.TYPE);
        if (state == null || state.waiting.isEmpty() && state.surges.isEmpty()) {
            return;
        }
        CityWorld cities = CityWorld.of(level);
        if (cities == null) {
            return;
        }
        if (level.getGameTime() % PACE == 0) {
            for (Iterator<SunState.Wait> waiting = state.waiting.iterator(); waiting.hasNext(); ) {
                SunState.Wait next = waiting.next();
                LevelChunk chunk = level.getChunkSource().getChunkNow(next.chunkX(), next.chunkZ());
                if (chunk != null) {
                    HiddenCity city = cities.hiddenAt(new BlockPos(next.cityX(), 0, next.cityZ()));
                    if (city != null) {
                        light(level, chunk, cities.site(city), next.district(), cities.litBiome());
                    }
                    waiting.remove();
                    state.setDirty();
                    break;
                }
            }
        }
        for (int i = 0; i < state.surges.size(); i++) {
            SunState.Surge surge = state.surges.get(i);
            HiddenCity city = cities.hiddenAt(new BlockPos(surge.cityX(), 0, surge.cityZ()));
            if (city != null && level.getChunkSource().getChunkNow(city.x() >> 4, city.z() >> 4) != null) {
                Surges.tick(level, city, cities.site(city), surge.ticksLeft());
                state.surges.set(i, new SunState.Surge(surge.cityX(), surge.cityZ(), surge.ticksLeft() - 1));
                state.setDirty();
            }
        }
        state.surges.removeIf(surge -> surge.ticksLeft() <= 0);
    }

    private static void light(ServerLevel level, LevelChunk chunk, HiddenSite site, int district, Holder<Biome> biome) {
        int minX = chunk.getPos().getMinBlockX();
        int minZ = chunk.getPos().getMinBlockZ();
        BlockState light = Blocks.LIGHT.defaultBlockState();
        for (int x = minX; x < minX + 16; x++) {
            for (int z = minZ; z < minZ + 16; z++) {
                if (site.districtAt(x, z) != district) {
                    continue;
                }
                for (int y = BOTTOM; y < TOP; y++) {
                    BlockPos pos = new BlockPos(x, y, z);
                    BlockState state = chunk.getBlockState(pos);
                    if (state.isAir()) {
                        if (site.isRay(x, y, z) && site.contains(x, y, z)) {
                            level.setBlock(pos, light, QUIETLY);
                        }
                    } else if (state.getBlock() instanceof CopperBulbBlock && !state.getValue(CopperBulbBlock.LIT) && site.contains(x, y, z)) {
                        level.setBlock(pos, state.setValue(CopperBulbBlock.LIT, true), QUIETLY);
                    } else if (site.shutter(x, y, z) == district && site.isShutter(state.getBlock().builtInRegistryHolder().key().identifier().getPath())) {
                        level.setBlock(pos, Blocks.AIR.defaultBlockState(), QUIETLY);
                    }
                }
            }
        }
        chunk.fillBiomes((x, y, z) -> site.districtAt(x, z) == district && y >= BOTTOM && site.contains(x, Math.max(y, HiddenSite.LAKE), z) ? biome : chunk.getBiome(x, y, z));
        chunk.markUnsaved();
        level.getChunkSource().chunkMap.resendBiomesForChunks(List.of(chunk));
        // What came with the dark does not like what it sees
        for (Monster monster : level.getEntitiesOfClass(Monster.class, new AABB(minX, BOTTOM, minZ, minX + 16, TOP, minZ + 16))) {
            monster.igniteForTicks(BURNS);
        }
        level.playSound(null, minX + 8, 0, minZ + 8, SoundEvents.COPPER_BULB_TURN_ON, SoundSource.BLOCKS, 4, 0.7F);
    }
}
