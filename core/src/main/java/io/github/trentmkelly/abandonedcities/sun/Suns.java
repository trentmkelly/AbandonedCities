package io.github.trentmkelly.abandonedcities.sun;

import io.github.trentmkelly.abandonedcities.builder.HiddenSite;
import io.github.trentmkelly.abandonedcities.game.Being;
import io.github.trentmkelly.abandonedcities.game.BlockKind;
import io.github.trentmkelly.abandonedcities.game.CityBiome;
import io.github.trentmkelly.abandonedcities.game.Sound;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.planner.HiddenCity;
import io.github.trentmkelly.abandonedcities.worldgen.Blocks;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import io.github.trentmkelly.abandonedcities.worldgen.Rule;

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
    /** The lamps of these cities, however old they look. */
    private static final String LAMP = "copper_bulb";

    private Suns() {
    }

    /** Somebody put a crystal into this socket. False if nothing comes of it. */
    public static boolean accept(World world, int x, int y, int z) {
        CityWorld cities = world.cities();
        HiddenCity city = cities == null || world.setting(Rule.REPAIRABLE_SUN) == 0 ? null : cities.hiddenAt(x, z);
        if (city == null) {
            return false;
        }
        HiddenSite site = cities.site(city);
        int number = site.socketAt(x, y, z);
        if (number < 0) {
            return false;
        }
        SunState state = world.recall(SunState.KIND);
        if (number < HiddenSite.DISTRICTS) {
            light(world, state, city, site, number);
        } else {
            state.surges.add(new SunState.Surge(city.x(), city.z(), Surges.LASTS));
            world.sound(Sound.END_PORTAL_SPAWN, city.x(), HiddenSite.SUN, city.z(), 12, 0.5F);
        }
        state.changed();
        return true;
    }

    private static void light(World world, SunState state, HiddenCity city, HiddenSite site, int district) {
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
        world.sound(Sound.BEACON_ACTIVATE, city.x(), HiddenSite.SUN, city.z(), 12, 0.6F);
        world.sound(Sound.IRON_DOOR_OPEN, city.x(), HiddenSite.SUN, city.z(), 12, 0.5F);
    }

    /** Once every tick for each dimension. */
    public static void tick(World world) {
        SunState state = world.recallIfAny(SunState.KIND);
        if (state == null || state.waiting.isEmpty() && state.surges.isEmpty()) {
            return;
        }
        CityWorld cities = world.cities();
        if (cities == null) {
            return;
        }
        if (world.time() % PACE == 0) {
            for (Iterator<SunState.Wait> waiting = state.waiting.iterator(); waiting.hasNext(); ) {
                SunState.Wait next = waiting.next();
                if (world.isLoaded(next.chunkX(), next.chunkZ())) {
                    HiddenCity city = cities.hiddenAt(next.cityX(), next.cityZ());
                    if (city != null) {
                        light(world, next.chunkX(), next.chunkZ(), cities.site(city), next.district());
                    }
                    waiting.remove();
                    state.changed();
                    break;
                }
            }
        }
        for (int i = 0; i < state.surges.size(); i++) {
            SunState.Surge surge = state.surges.get(i);
            HiddenCity city = cities.hiddenAt(surge.cityX(), surge.cityZ());
            if (city != null && world.isLoaded(city.x() >> 4, city.z() >> 4)) {
                Surges.tick(world, city, cities.site(city), surge.ticksLeft());
                state.surges.set(i, new SunState.Surge(surge.cityX(), surge.cityZ(), surge.ticksLeft() - 1));
                state.changed();
            }
        }
        state.surges.removeIf(surge -> surge.ticksLeft() <= 0);
    }

    private static void light(World world, int chunkX, int chunkZ, HiddenSite site, int district) {
        int minX = chunkX << 4;
        int minZ = chunkZ << 4;
        BlockKind light = Blocks.of("light");
        BlockKind air = Blocks.of("air");
        for (int x = minX; x < minX + 16; x++) {
            for (int z = minZ; z < minZ + 16; z++) {
                if (site.districtAt(x, z) != district) {
                    continue;
                }
                for (int y = BOTTOM; y < TOP; y++) {
                    BlockKind there = world.at(x, y, z);
                    if (there.isAir()) {
                        if (site.isRay(x, y, z) && site.contains(x, y, z)) {
                            world.set(x, y, z, light, World.How.QUIETLY);
                        }
                    } else if (there.name().endsWith(LAMP)) {
                        BlockKind lit = Blocks.of(there.name() + "[lit=true]");
                        if (!there.equals(lit) && site.contains(x, y, z)) {
                            world.set(x, y, z, lit, World.How.QUIETLY);
                        }
                    } else if (site.shutter(x, y, z) == district && site.isShutter(there.name())) {
                        world.set(x, y, z, air, World.How.QUIETLY);
                    }
                }
            }
        }
        world.paint(chunkX, chunkZ, (x, y, z, now) -> site.districtAt(x, z) == district && y >= BOTTOM && site.contains(x, Math.max(y, HiddenSite.LAKE), z) ? CityBiome.HIDDEN : null);
        // What came with the dark does not like what it sees
        for (Being monster : world.beings(minX, BOTTOM, minZ, minX + 16, TOP, minZ + 16, true)) {
            monster.ignite(BURNS);
        }
        world.sound(Sound.COPPER_BULB_ON, minX + 8, 0, minZ + 8, 4, 0.7F);
    }
}
