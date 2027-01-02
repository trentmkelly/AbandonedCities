package io.github.trentmkelly.abandonedcities.game;

/** The biomes of the mod, which lie over those that the land would have. */
public enum CityBiome {

    INFERNAL("infernal_city"), SUNKEN("sunken_city"), HIDDEN("hidden_city"), HIDDEN_DARK("hidden_city_dark"), BROKEN("broken_city"),
    /** Where a city of the End is whole. Endermen are different there. */
    MENDED("mended_city");

    public final String id;

    CityBiome(String id) {
        this.id = id;
    }

    /** Chooses the biome of a place, or null to leave it as it is. */
    @FunctionalInterface
    public interface Chooser {

        CityBiome at(int x, int y, int z);
    }
}
