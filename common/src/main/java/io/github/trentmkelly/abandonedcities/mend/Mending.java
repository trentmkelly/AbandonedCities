package io.github.trentmkelly.abandonedcities.mend;

import io.github.trentmkelly.abandonedcities.builder.BrokenSite;
import io.github.trentmkelly.abandonedcities.mend.MendState.Mended;
import io.github.trentmkelly.abandonedcities.mend.MendState.Wait;
import io.github.trentmkelly.abandonedcities.planner.BrokenCity;
import io.github.trentmkelly.abandonedcities.worldgen.CityRules;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Lets players put a city of the End together again, one third at a time. Chunks that nobody is near wait until somebody is. */
public final class Mending {

    private Mending() {
    }

    /** Somebody put a crystal into this socket. False if nothing comes of it. */
    public static boolean accept(ServerLevel level, BlockPos pos) {
        CityWorld cities = CityWorld.of(level);
        BrokenCity place = cities == null || !level.getGameRules().get(CityRules.MENDABLE_END_CITIES) ? null : cities.brokenAt(pos.getX(), pos.getZ());
        if (place == null) {
            return false;
        }
        BrokenSite site = cities.site(place);
        int part = site.socketAt(pos.getX(), pos.getY(), pos.getZ());
        if (part < 0) {
            return false;
        }
        MendState state = level.getDataStorage().computeIfAbsent(MendState.TYPE);
        Mended city = state.cities.stream().filter(one -> one.x == place.x() && one.z == place.z()).findFirst().orElse(null);
        if (city == null) {
            city = new Mended(place.x(), place.z(), 0, List.of());
            state.cities.add(city);
        }
        if ((city.parts >> part & 1) != 0) {
            // It was taken out and put back
            return true;
        }
        city.parts |= 1 << part;
        line(city, site, place, part);
        state.setDirty();
        int[] middle = site.middle();
        level.playSound(null, middle[0], middle[1], middle[2], SoundEvents.END_PORTAL_SPAWN, SoundSource.BLOCKS, 12, 0.5F);
        level.playSound(null, middle[0], middle[1], middle[2], SoundEvents.BEACON_ACTIVATE, SoundSource.BLOCKS, 12, 0.6F);
        level.sendParticles(ParticleTypes.REVERSE_PORTAL, true, true, middle[0] + 0.5, middle[1] + 2, middle[2] + 0.5, 400, 3, 6, 3, 0.6);
        return true;
    }

    /** Puts every chunk that this part has a say in where it belongs in the queue. */
    private static void line(Mended city, BrokenSite site, BrokenCity place, int part) {
        Map<Long, Wait> waits = new HashMap<>();
        city.waiting.forEach(wait -> waits.put(key(wait.x(), wait.z()), wait));
        for (int x = place.x() - BrokenCity.REACH >> 4; x <= place.x() + BrokenCity.REACH >> 4; x++) {
            for (int z = place.z() - BrokenCity.REACH >> 4; z <= place.z() + BrokenCity.REACH >> 4; z++) {
                if ((site.partsNear(x, z) >> part & 1) != 0) {
                    waits.merge(key(x, z), new Wait(x, z, 1 << part), (one, other) -> new Wait(one.x(), one.z(), one.missing() | other.missing()));
                }
            }
        }
        List<Wait> all = new ArrayList<>(waits.values());
        int[] middle = site.middle();
        all.sort(Comparator.<Wait>comparingDouble(wait -> Math.hypot((wait.x() << 4) + 8 - middle[0], (wait.z() << 4) + 8 - middle[2])).thenComparingInt(Wait::x).thenComparingInt(Wait::z));
        city.waiting.clear();
        city.waiting.addAll(all);
    }

    private static long key(int x, int z) {
        return (long) x << 32 | z & 0xffffffffL;
    }

    /** Once every tick for each dimension. */
    public static void tick(ServerLevel level) {
        MendState state = level.getDataStorage().get(MendState.TYPE);
        if (state == null || state.cities.stream().allMatch(city -> city.waiting.isEmpty())) {
            return;
        }
        CityWorld cities = CityWorld.of(level);
        if (cities == null) {
            return;
        }
        for (Mended city : state.cities) {
            BrokenCity place = city.waiting.isEmpty() ? null : cities.brokenAt(city.x, city.z);
            if (place != null && state.works(city).tick(level, cities, city)) {
                state.setDirty();
                if (city.waiting.isEmpty() && city.parts == BrokenSite.WHOLE) {
                    finale(level, cities.site(place).middle());
                }
            }
        }
    }

    /** Nothing is missing any more. */
    private static void finale(ServerLevel level, int[] middle) {
        level.playSound(null, middle[0], middle[1], middle[2], SoundEvents.BELL_RESONATE, SoundSource.BLOCKS, 20, 0.5F);
        level.playSound(null, middle[0], middle[1], middle[2], SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.BLOCKS, 20, 0.5F);
        level.sendParticles(ParticleTypes.END_ROD, true, true, middle[0] + 0.5, middle[1] + 30, middle[2] + 0.5, 300, 6, 20, 6, 0.15);
    }
}
