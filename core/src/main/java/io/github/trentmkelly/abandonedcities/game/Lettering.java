package io.github.trentmkelly.abandonedcities.game;

/**
 * Words in the air that need no block to hang on and can be read from afar.
 *
 * @param x       the middle of the text, and {@code y} its lower edge
 * @param facing  in degrees
 * @param scale   1 is a quarter of a block for each line
 * @param colour  as 0xRRGGBB
 */
public record Lettering(double x, double y, double z, float facing, double scale, int colour, String text) {
}
