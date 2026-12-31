package io.github.trentmkelly.abandonedcities.builder;

import java.util.List;
import java.util.regex.Pattern;

/** Blocks below the sea. */
final class Drowned {

    static final String WATER = "water";

    /** Blocks that share their place with water; the same list as in {@code designs/kit.py}. */
    private static final Pattern HOLDS_WATER = Pattern.compile("_stairs$|_slab$|_fence$|_wall$|_pane$|_bars$|(?<!sea_)lantern$|_chain$|^ladder$|_trapdoor$|_sign$|lightning_rod$|rail$"
            + "|^sea_pickle$|_coral$|_coral_fan$|_amethyst_bud$|_cluster$|candle$|campfire$|^conduit$|chest$|leaves$|_grate$|^scaffolding$|^pointed_dripstone$|^decorated_pot$|_shelf$|^heavy_core$");
    /** What does not survive when water rushes into a room. */
    private static final Pattern WASHES = Pattern.compile("torch$|_carpet$|_button$|_plate$|^lever$|^flower_pot$|^potted_|^redstone|_sapling$|_tulip$|_mushroom$|^fern$|_petals$|^snow$|^cake$|_head$|_skull$"
            + "|^(dandelion|poppy|cornflower|azure_bluet|oxeye_daisy|allium|lily_of_the_valley|wildflowers|leaf_litter|cobweb)$");
    private static final Pattern CORALS = Pattern.compile("_coral_block$");
    static final List<String> CORAL = List.of("tube", "brain", "bubble", "fire", "horn");

    private Drowned() {
    }

    /** This block with water in it, if it has room for any. */
    static String wet(String block) {
        String name = Skin.nameOf(block);
        if (WASHES.matcher(name).find()) {
            return WATER;
        }
        if (!HOLDS_WATER.matcher(name).find() || block.contains("waterlogged=")) {
            return block.contains("lit=true") && name.endsWith("candle") ? block.replace("lit=true", "lit=false") : block;
        }
        String soaked = block.endsWith("]") ? block.substring(0, block.length() - 1) + ",waterlogged=true]" : block + "[waterlogged=true]";
        return name.endsWith("candle") || name.endsWith("campfire") ? soaked.replace("lit=true", "lit=false") : soaked;
    }

    static boolean isCoral(String block) {
        return CORALS.matcher(block).find();
    }

    /** True for a whole block, on which something can grow. */
    static boolean isFull(String block) {
        return block != null && !block.equals(WATER) && !block.equals(Decay.AIR) && Decay.isFloor(block) && !block.startsWith(Building.LOOT) && !block.startsWith(Design.LIFE);
    }
}
