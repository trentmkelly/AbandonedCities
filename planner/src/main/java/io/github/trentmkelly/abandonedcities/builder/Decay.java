package io.github.trentmkelly.abandonedcities.builder;

import io.github.trentmkelly.abandonedcities.planner.Noise;
import io.github.trentmkelly.abandonedcities.planner.Rand;
import io.github.trentmkelly.abandonedcities.planner.Trait;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Pattern;

/**
 * How a city's ending shows, block by block. All damage comes in patches, so some corners are nearly untouched. A city
 * can also be intact, as if nothing ever happened to it.
 */
final class Decay {

    static final String AIR = "air";

    private static final Map<String, Boolean> FLOORS = new ConcurrentHashMap<>();
    private static final Pattern NOT_FULL = Pattern.compile("^(air|water|chest|snow|hopper|cauldron|composter|lectern|stonecutter|grindstone"
            + "|anvil|brewing_stand|enchanting_table|dirt_path|fern|bush|decorated_pot)$"
            + "|_slab|_stairs|_carpet|_fence|_wall|_pane|_bars|_chain|_door|_trapdoor|_bed$|_plate|_button|_grass|_sign|_head|_rod"
            + "|candle|lantern$(?<!sea_lantern)|cobweb|flower_pot|potted_|ladder|torch|rail|vine|campfire|leaf_litter|dead_bush|bell$");

    final double glass;
    final double collapse;
    final double holes;
    final double moss;
    final double soot;
    final double plants;
    final double boards;
    final double vines;
    final double drifts;
    /** Share of the lamps that still burn. */
    final double lights;
    final boolean craters;
    /** What ended the city, or {@code none} if it is intact. */
    final String ending;
    final boolean intact;

    private final long seed;
    private final Map<String, List<String>> worn;
    private final Noise patches;
    private final Noise fine;

    Decay(long seed, Trait ending, Map<String, List<String>> worn, boolean intact) {
        this.seed = seed;
        this.worn = worn;
        this.intact = intact;
        this.ending = intact ? "none" : ending.id();
        // Far outside the usual range, so that no roll ever breaks a window or a floor
        this.glass = intact ? 9 : ending.value("glass", 0.5);
        this.collapse = intact ? -9 : ending.value("collapse", 0.1);
        this.holes = intact ? -9 : ending.value("holes", 0.1);
        this.moss = intact ? 0 : ending.value("moss", 0);
        this.soot = intact ? 0 : ending.value("char", 0);
        this.plants = intact ? 0 : ending.value("plants", 0.1);
        this.boards = intact ? 0 : ending.value("boards", 0.05);
        this.vines = intact ? 0 : ending.value("vines", 0);
        this.drifts = intact ? 0 : ending.value("drifts", 0);
        this.lights = intact ? 1 : ending.value("lights", 0.04);
        this.craters = !intact && ending.value("craters", 0) > 0;
        this.patches = new Noise(seed ^ 0x51f1L);
        this.fine = new Noise(seed ^ 0x92a7L);
    }

    /** True for full blocks, which carpets, snow and drifts can lie on without seeming to float. */
    static boolean isFloor(String block) {
        return FLOORS.computeIfAbsent(block, name -> !name.contains("[") && !NOT_FULL.matcher(name).find());
    }

    double roll(int x, int y, int z) {
        return Rand.roll(seed, x, y, z);
    }

    /** Smooth, from about 0 to 1, with patches a few blocks wide. */
    double patch(double x, double z) {
        return Math.max(0, Math.min(1, fine.fractal(x / 7, z / 7, 2) + 0.5));
    }

    /** Smooth, from about 0 to 1, with patches the size of a street block. */
    double area(double x, double z) {
        return Math.max(0, Math.min(1, patches.fractal(x / 70, z / 70, 2) + 0.5));
    }

    /** The block, or what years of weather and the end itself made of it. */
    String wear(String block, int x, int y, int z) {
        if (intact) {
            return block;
        }
        double roll = roll(x, y, z);
        double patch = patch(x + y * 0.7, z - y * 0.6);
        if (soot > 0 && patch * 0.8 + area(x, z) * 0.5 + roll * 0.25 > 1.32 - soot * 0.62) {
            return roll < 0.5 ? "blackstone" : roll < 0.8 ? "black_concrete_powder" : "coal_block";
        }
        if (patch > 0.62 && roll < moss * 0.55) {
            return switch (block) {
                case "stone_bricks" -> "mossy_stone_bricks";
                case "cobblestone" -> "mossy_cobblestone";
                default -> roll < moss * 0.3 ? "moss_block" : block;
            };
        }
        List<String> others = worn.get(block);
        if (others != null && (patch > 0.6 && roll < 0.38 || roll < 0.025)) {
            return others.get(roll * 1000 % 1 < 0.7 ? 0 : 1);
        }
        return block;
    }
}
