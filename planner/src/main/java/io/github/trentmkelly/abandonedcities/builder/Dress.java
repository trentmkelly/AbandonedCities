package io.github.trentmkelly.abandonedcities.builder;

import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Turns the ordinary blocks that streets, tunnels and furniture are made of into what the Nether has instead: lava for
 * water, soul lanterns for lanterns.
 */
final class Dress {

    /** For highways, far from any city. */
    static final Dress PLAIN = new Dress("blackstone", "netherrack", "none");

    private static final Map<String, String> BLOCKS = Map.ofEntries(
            Map.entry("dirt", "netherrack"), Map.entry("coarse_dirt", "soul_soil"), Map.entry("rooted_dirt", "soul_soil"),
            Map.entry("dirt_path", "blackstone"), Map.entry("stone", "netherrack"), Map.entry("clay", "magma_block"),
            Map.entry("tuff", "basalt"), Map.entry("gravel", "blackstone"), Map.entry("sand", "gray_concrete_powder"), Map.entry("dead_bush", "skeleton_skull"),
            Map.entry("smooth_stone", "polished_blackstone"), Map.entry("smooth_stone_slab", "polished_blackstone_slab"),
            Map.entry("polished_andesite", "polished_basalt"), Map.entry("cobblestone", "blackstone"),
            Map.entry("stone_bricks", "nether_bricks"), Map.entry("cracked_stone_bricks", "cracked_nether_bricks"),
            Map.entry("stone_brick_wall", "nether_brick_wall"), Map.entry("stone_brick_stairs", "nether_brick_stairs"),
            Map.entry("stone_brick_slab", "nether_brick_slab"), Map.entry("mossy_stone_bricks", "nether_bricks"),
            Map.entry("mossy_cobblestone", "blackstone"),
            Map.entry("white_concrete", "smooth_quartz"), Map.entry("white_concrete_slab", "smooth_quartz_slab"),
            Map.entry("yellow_concrete", "red_nether_bricks"), Map.entry("yellow_concrete_slab", "red_nether_brick_slab"),
            Map.entry("light_gray_concrete", "polished_blackstone_bricks"), Map.entry("light_gray_concrete_slab", "polished_blackstone_brick_slab"),
            Map.entry("sea_lantern", "shroomlight"), Map.entry("lantern", "soul_lantern"), Map.entry("redstone_lamp", "shroomlight"),
            Map.entry("glass", "red_stained_glass"), Map.entry("glass_pane", "red_stained_glass_pane"),
            Map.entry("light_gray_stained_glass", "gray_stained_glass"), Map.entry("light_blue_stained_glass", "red_stained_glass"),
            Map.entry("cyan_stained_glass", "purple_stained_glass"), Map.entry("blue_stained_glass", "black_stained_glass"),
            Map.entry("white_terracotta", "terracotta"),
            Map.entry("hay_block", "bone_block"), Map.entry("cobweb", "cobweb"), Map.entry("dark_oak_fence", "nether_brick_fence"));

    private final Map<String, Optional<String>> known = new ConcurrentHashMap<>();
    private final String road;
    private final String grass;
    private final boolean frozen;

    /** @param ending  what became of the city */
    Dress(String road, String grass, String ending) {
        this.road = road;
        this.grass = grass;
        this.frozen = ending.equals("freeze");
    }

    /** What stands for this block, or null if nothing does and the place stays as it is. */
    String of(String block, boolean onTop) {
        if (block.equals("water")) {
            // Hell only froze over on the surface
            return !frozen ? "lava" : onTop ? "packed_ice" : "obsidian";
        }
        return known.computeIfAbsent(block, this::find).orElse(null);
    }

    /** The same for hand-drawn buildings, which already name blocks of the Nether, apart from what decay did to them. */
    String drawn(String block) {
        String name = Skin.nameOf(block);
        return name.startsWith("moss") || name.equals("vine") || name.equals("leaf_litter") ? of(block, false) : block;
    }

    private Optional<String> find(String block) {
        String name = Skin.nameOf(block);
        String state = block.substring(name.length());
        return switch (name) {
            case "vine", "leaf_litter" -> Optional.empty();
            case "moss_carpet" -> Optional.of(Decay.AIR);
            case "gray_concrete", "gray_concrete_powder" -> Optional.of(road);
            case "gray_concrete_slab" -> Optional.of(slab(road) + state);
            case "grass_block" -> Optional.of(grass);
            case "moss_block" -> Optional.of(grass.startsWith("warped") ? "warped_wart_block" : "nether_wart_block");
            // Roots only hold on to nylium and soul soil
            case "short_grass", "fern", "bush" -> Optional.of(grass.equals("netherrack") ? Decay.AIR
                    : grass.startsWith("warped") ? name.equals("bush") ? "warped_fungus" : "warped_roots" : name.equals("bush") ? "crimson_fungus" : "crimson_roots");
            default -> {
                String other = BLOCKS.get(name);
                yield Optional.of(other != null ? other + state : Skin.wooden(block));
            }
        };
    }

    static String slab(String block) {
        return block.replaceAll("(brick|tile)s$", "$1") + "_slab";
    }
}
