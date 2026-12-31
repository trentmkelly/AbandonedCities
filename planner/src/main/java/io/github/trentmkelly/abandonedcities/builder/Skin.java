package io.github.trentmkelly.abandonedcities.builder;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Turns the roles in a {@link Design} into the blocks of one city. Anything that is not a role stays as it is. */
final class Skin {

    /** Roles that show their age. Shapes such as stairs do not, because they would stop fitting. */
    private static final Set<String> WEARS = Set.of("wall", "accent", "trim", "foundation", "flat_roof", "floor", "paving", "road", "cobbles", "wood");

    /** What lamps in the End are while they shine. */
    static final String LAMP = "pearlescent_froglight";

    private final Map<String, String> roles = new HashMap<>();
    private final String wood;

    /** @param walls  the main and the second block of the outer walls */
    Skin(Palette palette, List<String> walls) {
        this.wood = palette.wood();
        roles.put("wall", walls.getFirst());
        roles.put("accent", walls.getLast());
        roles.put("trim", palette.carved());
        roles.put("trim_stairs", palette.carvedStairs());
        roles.put("trim_slab", palette.carvedSlab());
        roles.put("trim_wall", palette.carvedWall());
        roles.put("foundation", palette.foundation());
        roles.put("roof", palette.roof());
        roles.put("roof_stairs", palette.roofStairs());
        roles.put("roof_slab", palette.roofSlab());
        roles.put("flat_roof", palette.flatRoof());
        roles.put("floor", palette.floor());
        roles.put("paving", palette.paving().getFirst());
        roles.put("paving_2", palette.paving().getLast());
        roles.put("paving_slab", palette.pavingSlab());
        roles.put("cobbles", palette.cobbles());
        roles.put("cobbles_slab", palette.cobblesSlab());
        roles.put("road", palette.road());
        roles.put("grass", palette.grass());
        roles.put("lamp", LAMP);
        roles.put("wood", wood + "_planks");
        roles.put("wood_beam", wooden("stripped_" + wood + "_log"));
    }

    /** One of the city's pairs of wall blocks that contrast with the carved stone. */
    static List<String> walls(Palette palette, int choice) {
        List<List<String>> fitting = palette.walls().stream().filter(pair -> !pair.contains(palette.carved())).toList();
        if (fitting.isEmpty()) {
            fitting = palette.walls().stream().filter(pair -> !pair.getFirst().equals(palette.carved())).toList();
        }
        return fitting.get(Math.floorMod(choice, fitting.size()));
    }

    static String nameOf(String block) {
        int bracket = block.indexOf('[');
        return bracket < 0 ? block : block.substring(0, bracket);
    }

    static boolean wears(String block) {
        return WEARS.contains(block);
    }

    String block(String block) {
        String name = nameOf(block);
        String state = block.substring(name.length());
        String own = roles.get(name);
        if (name.equals("trim_wall") && own.endsWith("_fence")) {
            // Fences only know whether they join something, and have no post of their own
            state = state.replaceAll(",?up=(true|false)", "").replace("[,", "[").replace("=none", "=false").replace("=low", "=true").replace("=tall", "=true");
        }
        return own != null ? own + state : name.startsWith("wood_") ? wooden(wood + name.substring(4) + state) : block;
    }

    /** The trees of the Nether are fungi, so parts of them go by other names. */
    static String wooden(String block) {
        if (!block.contains("crimson_") && !block.contains("warped_")) {
            return block;
        }
        return block.contains("_leaves") ? block.contains("crimson_") ? "nether_wart_block" : "warped_wart_block"
                : block.replace("_log", "_stem").replace("_wood", "_hyphae");
    }
}
