package io.github.trentmkelly.abandonedcities.planner;

/**
 * World creation options. These must be saved with the world: changing them moves every city.
 *
 * @param citySpacing    average distance between major cities, in blocks
 * @param cityChance     chance that a suitable spot actually got a city
 * @param minCityRadius  radius of the smallest city, before its fortunes are applied
 * @param maxCityRadius  radius of the largest city, before its fortunes are applied
 * @param townSpacing    average distance between towns, in blocks
 * @param townChance     chance that a suitable spot actually got a town
 * @param extraHighways  false links cities sparsely, true adds alternative routes
 * @param villagerOutposts  whether villagers live on some bridges and in some towns
 * @param pillagerOutposts  whether pillagers hold some bridges and lie in wait on highways
 * @param sunkenSpacing  average distance between cities on the bed of the deep sea, in blocks, or 0 for none
 * @param hiddenSpacing  average distance between cities deep underground, in blocks, or 0 for none
 * @param siteSpacing    average distance between great sites far from any city, in blocks, or 0 for none
 */
public record WorldOptions(int citySpacing, double cityChance, int minCityRadius, int maxCityRadius,
                           int townSpacing, double townChance, boolean extraHighways,
                           boolean villagerOutposts, boolean pillagerOutposts, int sunkenSpacing, int hiddenSpacing, int siteSpacing) {

    /** Normal distance between sunken cities. */
    public static final int SUNKEN_SPACING = 16000;
    /** Normal distance between hidden cities. */
    public static final int HIDDEN_SPACING = 12000;
    /** Normal distance between great sites. */
    public static final int SITE_SPACING = 2800;
    /** The least distance at which one still fits between the others. */
    public static final int LEAST_SITE_SPACING = 1000;
    /** Normal distance between cities in the End. */
    public static final int END_SPACING = 6000;
    public static final WorldOptions DEFAULT = withSpacing(4000);

    public WorldOptions {
        if (citySpacing < 512 || townSpacing < 256) {
            throw new IllegalArgumentException("Spacing is too small");
        }
        if (sunkenSpacing != 0 && sunkenSpacing < 2000) {
            throw new IllegalArgumentException("Sunken cities are too close together");
        }
        if (hiddenSpacing != 0 && hiddenSpacing < 2000) {
            throw new IllegalArgumentException("Hidden cities are too close together");
        }
        if (siteSpacing != 0 && siteSpacing < LEAST_SITE_SPACING) {
            throw new IllegalArgumentException("Great sites are too close together");
        }
        if (minCityRadius < 64 || maxCityRadius < minCityRadius) {
            throw new IllegalArgumentException("Bad city radius range");
        }
    }

    /** Cities of the Nether are closer together, because distances there count eight times, and never too big for its caves. */
    public static WorldOptions forNether(int citySpacing, int maxCityRadius) {
        int max = Math.max(64, Math.min(maxCityRadius, (int) (citySpacing * 0.42)));
        return new WorldOptions(citySpacing, 0.9, Math.max(64, (int) (max * 0.5)), max, Math.max(700, citySpacing / 2), 0, false, false, false, 0, 0, 0);
    }

    /** The End only has cities of its own kind, about this far apart. */
    public static WorldOptions forEnd(int citySpacing) {
        return new WorldOptions(citySpacing, 0, 64, 64, 256, 0, false, false, false, 0, 0, 0);
    }

    /** The same cities and highways with nothing in between. */
    public WorldOptions withoutTowns() {
        return new WorldOptions(citySpacing, cityChance, minCityRadius, maxCityRadius, townSpacing, 0, extraHighways, villagerOutposts, pillagerOutposts, sunkenSpacing, hiddenSpacing, siteSpacing);
    }

    /** The same world, held by nobody or only by some. */
    public WorldOptions withOutposts(boolean villagers, boolean pillagers) {
        return new WorldOptions(citySpacing, cityChance, minCityRadius, maxCityRadius, townSpacing, townChance, extraHighways, villagers, pillagers, sunkenSpacing, hiddenSpacing, siteSpacing);
    }

    /** The same world with sunken cities about this far apart, or none if it is 0. */
    public WorldOptions withSunken(int spacing) {
        return new WorldOptions(citySpacing, cityChance, minCityRadius, maxCityRadius, townSpacing, townChance, extraHighways, villagerOutposts, pillagerOutposts, spacing, hiddenSpacing, siteSpacing);
    }

    /** The same world with hidden cities about this far apart, or none if it is 0. */
    public WorldOptions withHidden(int spacing) {
        return new WorldOptions(citySpacing, cityChance, minCityRadius, maxCityRadius, townSpacing, townChance, extraHighways, villagerOutposts, pillagerOutposts, sunkenSpacing, spacing, siteSpacing);
    }

    /** The same world with great sites about this far apart, or none if it is 0. */
    public WorldOptions withSites(int spacing) {
        return new WorldOptions(citySpacing, cityChance, minCityRadius, maxCityRadius, townSpacing, townChance, extraHighways, villagerOutposts, pillagerOutposts, sunkenSpacing, hiddenSpacing, spacing);
    }

    /** Scales sensibly from very rare cities to a nearly endless one. */
    public static WorldOptions withSpacing(int citySpacing) {
        int max = Math.min(720, (int) (citySpacing * 0.42));
        return new WorldOptions(citySpacing, 0.9, Math.max(64, (int) (max * 0.45)), Math.max(64, max),
                Math.max(700, Math.min(1500, citySpacing / 2)), 0.55, false, true, true, SUNKEN_SPACING, HIDDEN_SPACING, SITE_SPACING);
    }
}
