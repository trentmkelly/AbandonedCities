package io.github.trentmkelly.abandonedcities.game;

import java.util.ArrayList;
import java.util.List;

/**
 * Something to read.
 *
 * @param key      what it is called in the language files, or null if it is the same in all languages
 * @param english  the words themselves, with {@code %s} for each argument
 * @param colour   as 0xRRGGBB, or -1 for the usual one
 * @param shadow   false for ink on paper
 * @param more     what follows it
 */
public record Text(String key, String english, List<Object> arguments, int colour, boolean shadow, List<Text> more) {

    public static final int GOLD = 0xFFAA00;
    public static final int GRAY = 0xAAAAAA;
    public static final int DARK_GRAY = 0x555555;
    public static final int WHITE = 0xFFFFFF;
    public static final int DARK_AQUA = 0x00AAAA;

    /** The same in all languages. */
    public static Text plain(String words) {
        return new Text(null, words, List.of(), -1, true, List.of());
    }

    public static Text join(List<Text> parts) {
        return new Text(null, "", List.of(), -1, true, List.copyOf(parts));
    }

    public Text in(int colour) {
        return new Text(key, english, arguments, colour, shadow, more);
    }

    public Text inInk(int colour) {
        return new Text(key, english, arguments, colour, false, more);
    }

    public Text then(Text next) {
        List<Text> all = new ArrayList<>(more);
        all.add(next);
        return new Text(key, english, arguments, colour, shadow, List.copyOf(all));
    }
}
