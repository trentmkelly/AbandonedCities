package io.github.trentmkelly.abandonedcities.builder;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/** Everything that is named in the drawings and palettes, for finding out whether a version of the game has it all. */
public final class Inventory {

    private static final List<String> FOLDERS = List.of("", "town/", "outpost/", "nether/", "deep/", "hidden/", "end/", "site/");
    private static final List<String> PALETTES = List.of("", "nether/", "deep/", "hidden/", "end/");

    /**
     * @param blocks     with their properties
     * @param loot       tables for chests
     * @param creatures  whoever lives there
     */
    public record Names(Set<String> blocks, Set<String> loot, Set<String> creatures) {
    }

    private Inventory() {
    }

    public static Names all() {
        Names all = new Names(new TreeSet<>(), new TreeSet<>(), new TreeSet<>());
        all.blocks.addAll(Rubble.OTHERS);
        all.blocks.add("spawner");
        all.creatures.addAll(Spawners.MOBS);
        for (String folder : PALETTES) {
            Set<String> drawn = new TreeSet<>();
            for (String part : FOLDERS) {
                // Towns, outposts and great sites are painted with the palettes of the Overworld
                if (!part.equals(folder) && !(folder.isEmpty() && !PALETTES.contains(part))) {
                    continue;
                }
                Design.in(List.of(part)).values().forEach(designs -> designs.forEach(design -> {
                    for (int turns = 0; turns < 4; turns++) {
                        design.names(turns).forEach(name -> sort(name, drawn, all));
                    }
                }));
            }
            for (Palette palette : Palette.in(folder).values()) {
                for (List<String> walls : palette.walls()) {
                    Skin skin = new Skin(palette, walls);
                    drawn.forEach(name -> all.blocks.add(skin.block(name)));
                }
                palette.towers().forEach(all.blocks::addAll);
                palette.imports().forEach(all.blocks::addAll);
            }
            for (Map.Entry<String, List<String>> worn : Palette.wornIn(folder).entrySet()) {
                all.blocks.add(worn.getKey());
                all.blocks.addAll(worn.getValue());
            }
        }
        return all;
    }

    private static void sort(String name, Set<String> blocks, Names all) {
        if (name.startsWith(Building.LOOT)) {
            all.loot.add(Skin.nameOf(name).substring(Building.LOOT.length()));
        } else if (name.startsWith(Design.LIFE)) {
            all.creatures.add(name.substring(Design.LIFE.length()).split(":")[0]);
        } else if (!name.startsWith(Design.SOCKET)) {
            blocks.add(name);
        }
    }
}
