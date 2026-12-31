package io.github.trentmkelly.abandonedcities.legacy;

/** Keep the footprint and orientation of blocks introduced after 1.21.1.
 * Called once per distinct state by the shared BlockName cache. */
public final class Materials {
    private Materials() {}

    public static String block(String state) {
        if (state.startsWith("minecraft:")) state = state.substring("minecraft:".length());
        if (state.contains(":")) return state;
        int properties = state.indexOf('[');
        String name = properties < 0 ? state : state.substring(0, properties);
        String props = properties < 0 ? "" : state.substring(properties);
        if (name.endsWith("_shelf")) {
            // Bookshelves have facing, but no waterlogged property.
            return "chiseled_bookshelf" + props.replaceAll(",?waterlogged=(true|false)", "")
                    .replace("[,", "[").replace("[]", "");
        }
        if (name.endsWith("copper_golem_statue")) return name.replace("copper_golem_statue", "cut_copper");
        if (name.equals("dried_ghast")) return "skeleton_skull";
        if (name.equals("leaf_litter")) return "pink_petals" + props.replace("segment_amount", "flower_amount");
        return material(name) + props;
    }

    private static String material(String name) {
        if (name.contains("pale_oak")) return name.replace("pale_oak", "birch");
        if (name.endsWith("lightning_rod")) return "lightning_rod";
        if (name.endsWith("copper_chain") || name.equals("iron_chain")) return "chain";
        if (name.endsWith("copper_bars")) return "iron_bars";
        if (name.endsWith("copper_lantern")) return "lantern";
        if (name.endsWith("copper_chest")) return "chest";
        if (name.endsWith("_stairs") || name.endsWith("_slab")) {
            int suffix = name.lastIndexOf('_');
            String base = name.substring(0, suffix);
            if (base.endsWith("_concrete") || base.endsWith("_wool"))
                return colour(base.substring(0, base.lastIndexOf('_'))) + name.substring(suffix);
        }
        return switch (name) {
            case "bush", "firefly_bush" -> "fern";
            case "short_dry_grass", "tall_dry_grass" -> "dead_bush";
            case "wildflowers" -> "pink_petals";
            case "potted_closed_eyeblossom" -> "potted_allium";
            case "potted_open_eyeblossom" -> "potted_orange_tulip";
            case "straw_bed" -> "yellow_bed";
            case "calcite_pillar" -> "quartz_pillar";
            case "polished_calcite" -> "smooth_quartz";
            case "polished_calcite_bricks" -> "quartz_bricks";
            case "calcite_slab", "polished_calcite_brick_slab" -> "quartz_slab";
            case "calcite_stairs", "polished_calcite_brick_stairs" -> "quartz_stairs";
            case "polished_calcite_slab" -> "smooth_quartz_slab";
            case "polished_calcite_stairs" -> "smooth_quartz_stairs";
            case "calcite_wall", "polished_calcite_wall", "polished_calcite_brick_wall" -> "diorite_wall";
            case "resin_block" -> "orange_terracotta";
            case "chiseled_resin_bricks" -> "chiseled_red_sandstone";
            case "resin_bricks", "resin_brick_slab", "resin_brick_stairs" -> name.substring("resin_".length());
            case "cinnabar" -> "red_sandstone";
            case "polished_cinnabar" -> "smooth_red_sandstone";
            case "cinnabar_bricks" -> "red_nether_bricks";
            case "cinnabar_brick_wall" -> "red_nether_brick_wall";
            case "sulfur", "sulfur_slab", "sulfur_stairs", "polished_sulfur_wall" ->
                    name.replace("polished_", "").replace("sulfur", "sandstone");
            case "polished_sulfur", "polished_sulfur_slab", "polished_sulfur_stairs" ->
                    name.replace("polished_sulfur", "smooth_sandstone");
            case "packed_ice_bricks" -> "packed_ice";
            case "packed_ice_brick_stairs", "packed_ice_brick_slab" -> name.replace("packed_ice", "prismarine");
            default -> name;
        };
    }

    private static String colour(String dye) {
        return switch (dye) {
            case "white" -> "smooth_quartz";
            case "light_gray" -> "polished_andesite";
            case "gray" -> "polished_deepslate";
            case "black" -> "polished_blackstone";
            case "red" -> "red_nether_brick";
            case "orange" -> "smooth_red_sandstone";
            case "yellow" -> "bamboo";
            case "lime" -> "prismarine";
            case "green" -> "dark_prismarine";
            case "cyan" -> "oxidized_cut_copper";
            case "light_blue" -> "prismarine_brick";
            case "blue" -> "warped";
            case "magenta", "purple" -> "purpur";
            case "pink" -> "cherry";
            case "brown" -> "dark_oak";
            default -> throw new IllegalArgumentException("Unknown dye " + dye);
        };
    }
}
