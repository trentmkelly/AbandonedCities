package io.github.trentmkelly.abandonedcities.map;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import io.github.trentmkelly.abandonedcities.AbandonedCities;
import io.github.trentmkelly.abandonedcities.game.Game;
import io.github.trentmkelly.abandonedcities.game.Memory;
import io.github.trentmkelly.abandonedcities.game.World;
import io.github.trentmkelly.abandonedcities.planner.City;
import io.github.trentmkelly.abandonedcities.planner.CityMap;
import io.github.trentmkelly.abandonedcities.planner.CityMap.Ink;
import io.github.trentmkelly.abandonedcities.planner.Planner;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.function.Supplier;

/**
 * Remembers which of the game's numbered maps shows which sheet, so that everybody's copies share them. New sheets
 * are drawn on another thread; until one is ready the answer is -1 and the caller asks again later.
 */
public final class PrintedMaps extends Memory {

    private record Entry(Map<String, Integer> sheet, int id) {
    }

    /** As it is saved. */
    private record Saved(List<Entry> maps) {
    }

    private static final Gson GSON = new Gson();
    static final Kind<PrintedMaps> KIND = new Kind<>("printed_maps", () -> new PrintedMaps(new Saved(List.of())), json -> new PrintedMaps(GSON.fromJson(json, Saved.class)));

    /** Each holds a whole city in memory. */
    private static final int MOST_CITIES = 6;

    private static final class Colours {

        /** The closest colour the game's maps have for each ink. */
        static final byte[] OF_INK = new byte[Ink.values().length];

        static {
            for (Ink ink : Ink.values()) {
                OF_INK[ink.ordinal()] = closest(ink.rgb);
            }
        }
    }

    private final Map<OpenSheet, Integer> printed = new HashMap<>();
    private final Map<City, CompletableFuture<CityMap>> cities = new HashMap<>();
    private final Map<OpenSheet, CompletableFuture<byte[]>> drawing = new HashMap<>();

    private PrintedMaps(Saved saved) {
        for (Entry entry : saved.maps == null ? List.<Entry>of() : saved.maps) {
            OpenSheet sheet = OpenSheet.load(entry.sheet);
            if (sheet != null) {
                printed.put(sheet, entry.id);
            }
        }
    }

    @Override
    public JsonObject save() {
        return GSON.toJsonTree(new Saved(printed.entrySet().stream().map(entry -> new Entry(entry.getKey().save(), entry.getValue())).toList())).getAsJsonObject();
    }

    /** The map of a city, or null if it is still being surveyed. */
    CityMap survey(Planner planner, City city) {
        if (cities.size() >= MOST_CITIES && !cities.containsKey(city)) {
            cities.clear();
        }
        return finished(cities, city, () -> CityMap.of(planner, city));
    }

    /**
     * The game's number for a sheet, or -1 if it is still being drawn.
     *
     * @param city  whose places it shows, or null if it is a regional map
     */
    int print(World world, OpenSheet open, CityMap city, Supplier<Ink[]> picture) {
        Integer number = printed.get(open);
        if (number != null && world.hasMap(number)) {
            return number;
        }
        byte[] colours = finished(drawing, open, () -> {
            byte[] pixels = colour(picture.get());
            if (city != null) {
                Game.INSTANCE.drawSymbols(pixels, city, open.sheet());
            }
            return pixels;
        });
        if (colours == null) {
            return -1;
        }
        drawing.remove(open);
        if (number == null) {
            number = world.newMapNumber();
            printed.put(open, number);
            changed();
        }
        world.printMap(number, open.sheet(), colours);
        return number;
    }

    private static <K, V> V finished(Map<K, CompletableFuture<V>> jobs, K key, Supplier<V> work) {
        CompletableFuture<V> job = jobs.computeIfAbsent(key, k -> CompletableFuture.supplyAsync(work, Game.INSTANCE.background()));
        try {
            return job.getNow(null);
        } catch (CompletionException e) {
            AbandonedCities.LOG.error("Could not draw a map", e.getCause());
            // Stays in the list as something that never finishes, so that this is not tried 20 times a second
            jobs.put(key, new CompletableFuture<>());
            return null;
        }
    }

    private static byte[] colour(Ink[] pixels) {
        byte[] picture = new byte[pixels.length];
        for (int i = 0; i < pixels.length; i++) {
            picture[i] = Colours.OF_INK[pixels[i].ordinal()];
        }
        return picture;
    }

    /** The number of the map colour that looks most like this one. */
    public static byte closest(int rgb) {
        int[] colours = Game.INSTANCE.mapColours();
        int least = Integer.MAX_VALUE;
        int best = 0;
        for (int i = 0; i < colours.length; i++) {
            int off = 0;
            for (int shift = 0; shift <= 16; shift += 8) {
                int delta = (colours[i] >> shift & 255) - (rgb >> shift & 255);
                off += delta * delta;
            }
            if (colours[i] >= 0 && off < least) {
                least = off;
                best = i;
            }
        }
        return (byte) best;
    }

    /** The closest city, or null if there is none for a long way. */
    static City nearest(Planner planner, double x, double z) {
        for (int reach = 3000; reach <= 12000; reach *= 2) {
            City best = null;
            for (City city : planner.citiesIn((int) x - reach, (int) z - reach, (int) x + reach, (int) z + reach)) {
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
