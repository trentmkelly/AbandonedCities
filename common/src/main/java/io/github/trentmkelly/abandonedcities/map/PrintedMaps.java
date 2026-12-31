package io.github.trentmkelly.abandonedcities.map;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Ink;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.Planner;
import io.github.trentmkelly.abandonedcities.platform.Platform;
import io.github.trentmkelly.abandonedcities.worldgen.CityWorld;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Util;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;
import net.minecraft.world.level.saveddata.maps.MapId;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.function.Supplier;

/**
 * Remembers which of the game's numbered maps shows which sheet, so that everybody's copies share them. New sheets
 * are drawn on another thread; until one is ready the answer is null and the caller asks again later.
 */
final class PrintedMaps extends SavedData {

    private record Entry(OpenSheet sheet, int id) {

        static final Codec<Entry> CODEC = RecordCodecBuilder.create(instance -> instance.group(
                OpenSheet.CODEC.fieldOf("sheet").forGetter(Entry::sheet),
                Codec.INT.fieldOf("id").forGetter(Entry::id)
        ).apply(instance, Entry::new));
    }

    private static final Codec<PrintedMaps> CODEC = Entry.CODEC.listOf().fieldOf("maps").codec()
            .xmap(PrintedMaps::new, PrintedMaps::entries);
    private static final SavedDataType<PrintedMaps> TYPE = new SavedDataType<>(CityItems.id("printed_maps"),
            () -> new PrintedMaps(List.of()), CODEC, DataFixTypes.SAVED_DATA_MAP_INDEX);

    /** Each holds a whole city in memory. */
    private static final int MOST_CITIES = 6;
    private static final byte[] COLOURS = colours();

    private final Map<OpenSheet, MapId> printed = new HashMap<>();
    private final Map<City, CompletableFuture<CityMap>> cities = new HashMap<>();
    private final Map<OpenSheet, CompletableFuture<byte[]>> drawing = new HashMap<>();

    private PrintedMaps(List<Entry> entries) {
        entries.forEach(entry -> printed.put(entry.sheet, new MapId(entry.id)));
    }

    private List<Entry> entries() {
        return printed.entrySet().stream().map(entry -> new Entry(entry.getKey(), entry.getValue().id())).toList();
    }

    static PrintedMaps of(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(TYPE);
    }

    /** The map of a city, or null if it is still being surveyed. */
    CityMap survey(Planner planner, City city) {
        if (cities.size() >= MOST_CITIES && !cities.containsKey(city)) {
            cities.clear();
        }
        return finished(cities, city, () -> CityMap.of(planner, city));
    }

    /** The game's number for a sheet, or null if it is still being drawn. */
    MapId print(ServerLevel level, OpenSheet open, CityMap city, Supplier<Ink[]> picture) {
        MapId id = printed.get(open);
        if (id != null && level.getMapData(id) != null) {
            return id;
        }
        byte[] colours = finished(drawing, open, () -> {
            byte[] pixels = colour(picture.get());
            if (city != null) {
                Platform.INSTANCE.printIcons(pixels, city, open.sheet());
            }
            return pixels;
        });
        if (colours == null) {
            return null;
        }
        drawing.remove(open);
        if (id == null) {
            id = level.getFreeMapId();
            printed.put(open, id);
            setDirty();
        }
        level.setMapData(id, data(level, open.sheet(), colours));
        return id;
    }

    private static <K, V> V finished(Map<K, CompletableFuture<V>> jobs, K key, Supplier<V> work) {
        CompletableFuture<V> job = jobs.computeIfAbsent(key, k -> CompletableFuture.supplyAsync(work, Util.backgroundExecutor()));
        if (job.isCompletedExceptionally()) {
            AbandonedCities.LOG.error("Could not draw a map", job.exceptionNow());
            // Stays in the list as something that never finishes, so that this is not tried 20 times a second
            jobs.put(key, new CompletableFuture<>());
            return null;
        }
        return job.getNow(null);
    }

    /** Goes through the save format, because the game itself only makes maps that line up with its own grid. */
    private static MapItemSavedData data(ServerLevel level, CityMap.Sheet sheet, byte[] picture) {
        CompoundTag tag = new CompoundTag();
        tag.putString("dimension", level.dimension().identifier().toString());
        tag.putInt("xCenter", sheet.centreX());
        tag.putInt("zCenter", sheet.centreZ());
        tag.putByte("scale", (byte) sheet.scale());
        tag.putByteArray("colors", picture);
        tag.putBoolean("trackingPosition", true);
        // Whoever is far away sees at the edge which way to go
        tag.putBoolean("unlimitedTracking", true);
        // Keeps the game from drawing the land over it
        tag.putBoolean("locked", true);
        MapItemSavedData data = MapItemSavedData.CODEC.parse(NbtOps.INSTANCE, tag).getOrThrow();
        data.setDirty();
        return data;
    }

    private static byte[] colour(Ink[] pixels) {
        byte[] picture = new byte[pixels.length];
        for (int i = 0; i < pixels.length; i++) {
            picture[i] = COLOURS[pixels[i].ordinal()];
        }
        return picture;
    }

    /** The closest colour the game's maps have for each ink. */
    private static byte[] colours() {
        byte[] colours = new byte[Ink.values().length];
        for (Ink ink : Ink.values()) {
            colours[ink.ordinal()] = closest(ink.rgb);
        }
        return colours;
    }

    static byte closest(int target) {
        int least = Integer.MAX_VALUE;
        byte best = 0;
        for (int id = 1; id < 64; id++) {
            MapColor colour = MapColor.byId(id);
            if (colour == MapColor.NONE) {
                continue;
            }
            for (MapColor.Brightness brightness : MapColor.Brightness.values()) {
                int rgb = colour.calculateARGBColor(brightness);
                int off = 0;
                for (int shift = 0; shift <= 16; shift += 8) {
                    int delta = (rgb >> shift & 255) - (target >> shift & 255);
                    off += delta * delta;
                }
                if (off < least) {
                    least = off;
                    best = colour.getPackedId(brightness);
                }
            }
        }
        return best;
    }

    /** The closest city, or null if there is none for a long way. */
    static City nearest(CityWorld cities, double x, double z) {
        for (int reach = 3000; reach <= 12000; reach *= 2) {
            City best = null;
            for (City city : cities.planner().citiesIn((int) x - reach, (int) z - reach, (int) x + reach, (int) z + reach)) {
                best = best == null || beyond(city, x, z) < beyond(best, x, z) ? city : best;
            }
            if (best != null) {
                return best;
            }
        }
        return null;
    }

    /** How far it is to the outskirts. */
    static double beyond(City city, double x, double z) {
        return Math.hypot(city.x() - x, city.z() - z) - city.radius();
    }
}
