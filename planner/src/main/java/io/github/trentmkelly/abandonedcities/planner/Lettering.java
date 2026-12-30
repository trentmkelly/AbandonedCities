package io.github.trentmkelly.abandonedcities.planner;

import java.util.Map;

/** Capital letters small enough to print a name on a map. */
final class Lettering {

    private static final String[] SPACE = {"..", "..", "..", "..", ".."};
    private static final Map<Character, String[]> LETTERS = Map.ofEntries(
            Map.entry('A', new String[]{".#.", "#.#", "###", "#.#", "#.#"}),
            Map.entry('B', new String[]{"##.", "#.#", "##.", "#.#", "##."}),
            Map.entry('C', new String[]{".##", "#..", "#..", "#..", ".##"}),
            Map.entry('D', new String[]{"##.", "#.#", "#.#", "#.#", "##."}),
            Map.entry('E', new String[]{"###", "#..", "##.", "#..", "###"}),
            Map.entry('F', new String[]{"###", "#..", "##.", "#..", "#.."}),
            Map.entry('G', new String[]{".###", "#...", "#.##", "#..#", ".###"}),
            Map.entry('H', new String[]{"#.#", "#.#", "###", "#.#", "#.#"}),
            Map.entry('I', new String[]{"#", "#", "#", "#", "#"}),
            Map.entry('J', new String[]{"..#", "..#", "..#", "#.#", ".#."}),
            Map.entry('K', new String[]{"#.#", "#.#", "##.", "#.#", "#.#"}),
            Map.entry('L', new String[]{"#..", "#..", "#..", "#..", "###"}),
            Map.entry('M', new String[]{"#...#", "##.##", "#.#.#", "#...#", "#...#"}),
            Map.entry('N', new String[]{"#..#", "##.#", "#.##", "#..#", "#..#"}),
            Map.entry('O', new String[]{".##.", "#..#", "#..#", "#..#", ".##."}),
            Map.entry('P', new String[]{"##.", "#.#", "##.", "#..", "#.."}),
            Map.entry('Q', new String[]{".##.", "#..#", "#..#", "#.#.", ".#.#"}),
            Map.entry('R', new String[]{"##.", "#.#", "##.", "#.#", "#.#"}),
            Map.entry('S', new String[]{".##", "#..", ".#.", "..#", "##."}),
            Map.entry('T', new String[]{"###", ".#.", ".#.", ".#.", ".#."}),
            Map.entry('U', new String[]{"#.#", "#.#", "#.#", "#.#", "###"}),
            Map.entry('V', new String[]{"#.#", "#.#", "#.#", "#.#", ".#."}),
            Map.entry('W', new String[]{"#...#", "#...#", "#.#.#", "##.##", "#...#"}),
            Map.entry('X', new String[]{"#.#", "#.#", ".#.", "#.#", "#.#"}),
            Map.entry('Y', new String[]{"#.#", "#.#", ".#.", ".#.", ".#."}),
            Map.entry('Z', new String[]{"###", "..#", ".#.", "#..", "###"}));

    private Lettering() {
    }

    /** Five rows, with a # wherever there is ink. Letters differ in width. */
    static String[] rows(char letter) {
        return LETTERS.getOrDefault(letter, SPACE);
    }

    static int width(String text) {
        int width = -1;
        for (char letter : text.toCharArray()) {
            width += rows(letter)[0].length() + 1;
        }
        return Math.max(0, width);
    }
}
