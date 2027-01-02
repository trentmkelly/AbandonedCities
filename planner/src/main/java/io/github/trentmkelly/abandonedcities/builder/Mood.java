package io.github.trentmkelly.abandonedcities.builder;

/**
 * The state in which players find a city.
 *
 * @param damage  how much is broken, from {@link #WHOLE} to {@link #RUBBLE}
 * @param recent  true if its people left only minutes ago. Only cities below the ground make a difference between the two
 */
public record Mood(int damage, boolean recent) {

    /** Nothing is broken, and the lights are on. */
    public static final int WHOLE = 0;
    /** Empty for a few years: dust, weeds and the odd broken window. */
    public static final int DESERTED = 1;
    /** Empty for decades, but hardly anything has come down yet. */
    public static final int WEATHERED = 2;
    /** What cities are like unless somebody says otherwise. */
    public static final int RUINED = 3;
    /** About half of the buildings are broken open, and the streets have craters. */
    public static final int BATTERED = 4;
    /** Whole blocks came down, and little of the rest is complete. */
    public static final int SHATTERED = 5;
    /** Smoking heaps with a few pieces of wall in them. */
    public static final int RUBBLE = 6;

    public Mood {
        if (damage < WHOLE || damage > RUBBLE) {
            throw new IllegalArgumentException("No such damage: " + damage);
        }
    }

    public boolean intact() {
        return damage == WHOLE;
    }

    /** Picks what belongs to a damage from a list that starts with {@link #WHOLE}. */
    static double at(int damage, double... values) {
        return values[damage];
    }
}
