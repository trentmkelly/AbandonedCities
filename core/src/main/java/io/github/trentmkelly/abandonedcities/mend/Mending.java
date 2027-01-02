package io.github.trentmkelly.abandonedcities.mend;

import io.github.trentmkelly.abandonedcities.builder.BrokenSite;
import io.github.trentmkelly.abandonedcities.game.Sound;
import io.github.trentmkelly.abandonedcities.game.Spark;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.mend.MendState.Mended;
import io.github.trentmkelly.abandonedcities.mend.MendState.Wait;
import io.github.trentmkelly.abandonedcities.planner.BrokenCity;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import io.github.trentmkelly.abandonedcities.worldgen.Rule;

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
    public static boolean accept(World world, int x, int y, int z) {
        CityWorld cities = world.cities();
        BrokenCity place = cities == null || world.setting(Rule.MENDABLE_END_CITIES) == 0 ? null : cities.brokenAt(x, z);
        if (place == null) {
            return false;
        }
        BrokenSite site = cities.site(place);
        int part = site.socketAt(x, y, z);
        if (part < 0) {
            return false;
        }
        MendState state = world.recall(MendState.KIND);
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
        state.changed();
        int[] middle = site.middle();
        world.sound(Sound.END_PORTAL_SPAWN, middle[0], middle[1], middle[2], 12, 0.5F);
        world.sound(Sound.BEACON_ACTIVATE, middle[0], middle[1], middle[2], 12, 0.6F);
        world.sparks(Spark.REVERSE_PORTAL, middle[0] + 0.5, middle[1] + 2, middle[2] + 0.5, 400, 3, 6, 3, 0.6);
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
    public static void tick(World world) {
        MendState state = world.recallIfAny(MendState.KIND);
        if (state == null || state.cities.stream().allMatch(city -> city.waiting.isEmpty())) {
            return;
        }
        CityWorld cities = world.cities();
        if (cities == null) {
            return;
        }
        for (Mended city : state.cities) {
            BrokenCity place = city.waiting.isEmpty() ? null : cities.brokenAt(city.x, city.z);
            if (place != null && state.works(city).tick(world, cities, city)) {
                state.changed();
                if (city.waiting.isEmpty() && city.parts == BrokenSite.WHOLE) {
                    finale(world, cities.site(place).middle());
                }
            }
        }
    }

    /** Nothing is missing any more. */
    private static void finale(World world, int[] middle) {
        world.sound(Sound.BELL_RESONATE, middle[0], middle[1], middle[2], 20, 0.5F);
        world.sound(Sound.AMETHYST_RESONATE, middle[0], middle[1], middle[2], 20, 0.5F);
        world.sparks(Spark.END_ROD, middle[0] + 0.5, middle[1] + 30, middle[2] + 0.5, 300, 6, 20, 6, 0.15);
    }
}
