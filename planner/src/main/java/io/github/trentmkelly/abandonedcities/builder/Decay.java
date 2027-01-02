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
    /** How badly a building has to be hit to come down altogether, on the scale that {@link #collapse} decides about too. */
    final double razed;
    /** Chance that something still burns in a heap. */
    final double smoke;
    /** What ended the city, or {@code none} if it is intact. */
    final String ending;
    final boolean intact;
    /** See {@link Mood}. */
    final int damage;

    private final long seed;
    private final Map<String, List<String>> worn;
    private final Noise patches;
    private final Noise fine;

    /** @param damage  see {@link Mood} */
    Decay(long seed, Trait ending, Map<String, List<String>> worn, int damage) {
        this.seed = seed;
        this.worn = worn;
        this.damage = damage;
        this.intact = damage == Mood.WHOLE;
        this.ending = intact ? "none" : ending.id();
        // Each ending says what a ruined city looks like. Everything else is less of it, or more.
        double glass = ending.value("glass", 0.5);
        double collapse = ending.value("collapse", 0.1);
        double holes = ending.value("holes", 0.1);
        double moss = ending.value("moss", 0);
        double soot = ending.value("char", 0);
        double plants = ending.value("plants", 0.1);
        double vines = ending.value("vines", 0);
        double lights = ending.value("lights", 0.04);
        // Some are far outside the usual range, so that no roll ever breaks a window or a floor, or that every one does
        this.glass = Mood.at(damage, 9, glass + (1.02 - glass) * 0.85, glass + (1.02 - glass) * 0.45, glass, glass * 0.5, glass * 0.1, -9);
        this.collapse = Mood.at(damage, -9, -9, collapse * 0.35, collapse, 0.35 + collapse * 0.6, 0.75 + collapse * 0.3, 9);
        this.holes = Mood.at(damage, -9, holes * 0.1, holes * 0.55, holes, holes + 0.12, holes + 0.25, holes + 0.35);
        this.moss = Mood.at(damage, 0, moss * 0.3, moss * 0.7, moss, moss * 0.8, moss * 0.5, moss * 0.35);
        this.soot = Mood.at(damage, 0, soot * 0.3, soot * 0.7, soot, Math.max(soot, 0.2 + soot * 0.5), 0.42 + soot * 0.4, 0.58 + soot * 0.3);
        this.plants = Mood.at(damage, 0, plants * 0.45, plants * 0.75, plants, plants * 0.7, plants * 0.35, plants * 0.15);
        this.boards = ending.value("boards", 0.05) * Mood.at(damage, 0, 1, 1, 1, 0.5, 0, 0);
        this.vines = Mood.at(damage, 0, vines * 0.3, vines * 0.7, vines, vines * 0.6, vines * 0.2, 0);
        this.drifts = ending.value("drifts", 0) * Mood.at(damage, 0, 0.35, 0.7, 1, 1, 0.9, 0.7);
        this.lights = Mood.at(damage, 1, Math.max(lights, 0.35), Math.max(lights, 0.12), lights, lights * 0.5, 0, 0);
        this.craters = damage > Mood.RUINED || !intact && ending.value("craters", 0) > 0;
        this.razed = Mood.at(damage, 9, 9, 9, 9, 1.0, 0.6, -9);
        this.smoke = Mood.at(damage, 0, 0, 0, 0, 0, 0.35, 0.7);
        this.patches = new Noise(seed ^ 0x51f1L);
        this.fine = new Noise(seed ^ 0x92a7L);
    }

    /** The same city, but for something that hangs or is not worth a heap: it breaks, but never comes down as rubble. */
    Decay withoutHeaps(Trait ending) {
        return damage <= Mood.BATTERED ? this : new Decay(seed, ending, worn, Mood.BATTERED);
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
            // Powder would come down from ceilings, and there is more of this where more burned
            return roll < 0.5 ? "blackstone" : roll < 0.8 ? damage > Mood.RUINED ? "smooth_basalt" : "black_concrete_powder" : "coal_block";
        }
        if (patch > 0.62 && roll < moss * 0.55) {
            return switch (block) {
                case "stone_bricks" -> "mossy_stone_bricks";
                case "cobblestone" -> "mossy_cobblestone";
                default -> roll < moss * 0.3 ? "moss_block" : block;
            };
        }
        List<String> others = worn.get(block);
        boolean cracked = damage > Mood.RUINED ? patch > 0.45 && roll < 0.5 : patch > 0.6 && roll < 0.38;
        if (others != null && (cracked || roll < 0.025)) {
            return others.get(roll * 1000 % 1 < 0.7 ? 0 : 1);
        }
        return block;
    }
}
